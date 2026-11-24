"""The gift agent graph (Stage A, step 5).

extract_mention -> resolve_recipient -> extract -> check_missing
    -> (missing, not asked yet) ask -> extract           [questions interrupt, one round]
    -> write_header -> suggest <-> tools -> END

Only the State fields used so far are defined. The rest of the planned State
(docs/DESIGN.md) is added in later steps, together with the nodes that write them.
"""

import uuid
from dataclasses import dataclass, field
from datetime import date
from typing import Annotated, Literal

from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, START, StateGraph, add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.runtime import Runtime
from langgraph.types import interrupt
from pydantic import BaseModel, Field
from typing_extensions import TypedDict

from catalog import search_catalog
from critical import ABOUT_KEYS, OCCASIONS, fill_defaults, resolve_fields
from memory import age, current_relation, find_candidates, gift_history

MODEL = "gemini-3.5-flash-lite"
MAX_SEARCHES = 3
RELATIONS = ["brother", "sister", "mother", "father", "son", "daughter", "partner", "friend", "colleague", "other"]


# ---------- context, state and schemas ----------

@dataclass
class Context:
    """Per-run values that are not conversation state (passed as invoke(..., context=...))."""
    user_id: str
    today: date = field(default_factory=date.today)  # fixed in evaluation, for reproducible ages


class State(TypedDict):
    # add_messages is the reducer: returned messages are appended, not overwritten.
    messages: Annotated[list[AnyMessage], add_messages]
    mention: dict
    recipient: dict
    recipient_is_new: bool
    similar_recipient: str | None
    request: dict          # what extract read from the user's messages (raw)
    learned_facts: list    # facts stated in this conversation; overwrite: extract recomputes them from all messages
    fields: dict           # critical field -> {"value", "source"}; source != "message" is shown as an assumption
    missing: list          # critical fields still missing (empty after defaults are filled)
    questions_asked: bool  # stop condition: at most one round of questions
    header: str


class RecipientMention(BaseModel):
    """Structured output of extract_mention (the model only reads the text; code does the matching)."""
    name: str | None = Field(description="The recipient's name exactly as written, or null if no name is given")
    relation: Literal[tuple(RELATIONS)] | None = Field(description="The recipient's relation to the user, or null")
    phrasing: Literal["known", "new"] = Field(
        description="'new' if the user introduces the person as someone not mentioned before "
        "(e.g. 'I have a friend called X'), otherwise 'known' (e.g. 'for my friend X', 'for my brother')"
    )


class ClarifyAnswer(BaseModel):
    """Resume value of the 'clarify' interrupt. recipient_id None means: none of these, a new person."""
    recipient_id: str | None


class GiftRequest(BaseModel):
    """Structured output of extract. Only what the user said; nothing is inferred or computed here."""
    occasion: Literal[tuple(OCCASIONS)] | None = Field(description="The occasion, or null if not said")
    event_date: date | None = Field(description="The event date if the user gave one, or null")
    budget_max: float | None = Field(description="Maximum budget in ILS if the user gave an amount, or null")
    style: str | None = Field(description="Requested gift style (e.g. practical, experience, surprising, trendy), or null")
    new_facts: list[str] = Field(
        description="Facts about the recipient's tastes or life stated by the user (hobbies, what they already have, "
        "dislikes, sizes), short, in the user's language. NOT their name or relation to the user "
        "(e.g. 'a friend called X' is not a fact), and not the occasion, budget or style. Empty list if none."
    )
    just_suggest: bool = Field(description="True if the user asked not to be asked questions (e.g. 'just suggest')")


class QuestionsAnswer(BaseModel):
    """Resume value of the 'questions' interrupt: field -> answer text (empty = skipped)."""
    answers: dict[str, str]


llm = ChatGoogleGenerativeAI(model=MODEL)  # no temperature: this model ignores it
llm_with_tools = llm.bind_tools([search_catalog])
mention_extractor = llm.with_structured_output(RecipientMention)
request_extractor = llm.with_structured_output(GiftRequest)


# ---------- helpers (code, no model) ----------

def new_recipient(mention, today):
    """A temporary profile. It lives only in the State until the closing gate approves saving it."""
    relation = mention["relation"]
    facts = [{"value": relation, "learned_at": today.isoformat(), "source": "user"}] if relation else []
    return {
        "recipient_id": f"tmp_{uuid.uuid4().hex[:8]}",
        "name": mention["name"],
        "label": mention["name"] or relation or "unknown",
        "aliases": [], "relations": facts,
        "birth_date": None, "birth_year": None, "birth_year_estimated": False, "hebrew_calendar": False,
        "constraints": [], "unchecked_constraints": [],
        "owns": [], "dislikes": [], "interests": [], "sizes": [],
    }


def profile_facts(profile, today):
    """The profile as plain lines for a prompt: only stored facts, each with the date it was learned."""
    lines = [f"label: {profile['label']}", f"relation: {current_relation(profile)}"]
    years, estimated = age(profile, today)
    if years is not None:
        lines.append(f"age: {years}" + (" (estimated)" if estimated else ""))
    for key in ["constraints", "unchecked_constraints", "owns", "dislikes", "interests", "sizes"]:
        for fact in profile[key]:
            lines.append(f"{key}: {fact['value']} (learned {fact['learned_at']})")
    return "\n".join(lines)


# ---------- nodes ----------

MENTION_PROMPT = "Extract who the gift is for from the user's message."


def extract_mention(state: State):
    # Separate node from resolve_recipient on purpose: on resume after an interrupt,
    # the interrupted node runs again from its start. Keeping the model call here
    # means it is not repeated (and cannot change its answer) when the user answers "which Dani?".
    mention = mention_extractor.invoke([SystemMessage(MENTION_PROMPT), state["messages"][-1]])
    return {"mention": mention.model_dump()}


def resolve_recipient(state: State, runtime: Runtime[Context]):
    mention, today = state["mention"], runtime.context.today
    candidates = find_candidates(runtime.store, runtime.context.user_id, mention["name"], mention["relation"])

    if mention["phrasing"] == "new" or not candidates:
        # Strong match (same name and relation) is only mentioned in the header, not a stop (decision 8).
        similar = [p for p in candidates if current_relation(p) == mention["relation"]]
        return {
            "recipient": new_recipient(mention, today),
            "recipient_is_new": True,
            "similar_recipient": similar[0]["label"] if similar and mention["phrasing"] == "new" else None,
        }

    if len(candidates) == 1:
        chosen = candidates[0]
    else:
        options = [{"recipient_id": p["recipient_id"], "label": p["label"]} for p in candidates]
        answer = ClarifyAnswer.model_validate(
            interrupt({"kind": "clarify", "question": "Which recipient?", "options": options})
        )
        if answer.recipient_id is None:
            return {"recipient": new_recipient(mention, today), "recipient_is_new": True, "similar_recipient": None}
        matches = [p for p in candidates if p["recipient_id"] == answer.recipient_id]
        if not matches:
            raise ValueError(f"clarify answer {answer.recipient_id!r} is not one of the options")
        chosen = matches[0]

    return {"recipient": chosen, "recipient_is_new": False, "similar_recipient": None}


EXTRACT_PROMPT = (
    "Extract the gift request from the user's messages (the first message, and possibly answers to questions). "
    "Use only what the user wrote; leave a field null if it was not said. Today is {today}."
)


def extract(state: State, runtime: Runtime[Context]):
    # Reads ALL the user's messages every time (the request and, after `ask`, the answers),
    # so its output replaces the previous one instead of being appended to it.
    today = runtime.context.today
    human = [m for m in state["messages"] if m.type == "human"]
    request = request_extractor.invoke([SystemMessage(EXTRACT_PROMPT.format(today=today.isoformat()))] + human)
    data = request.model_dump(mode="json")
    learned = [{"value": f, "learned_at": today.isoformat(), "source": "user"} for f in data["new_facts"]]
    return {"request": data, "learned_facts": learned}


def check_missing(state: State, runtime: Runtime[Context]):
    store, user_id, request = runtime.store, runtime.context.user_id, state["request"]
    recipient = state["recipient"]
    recipient_gifts = [] if state["recipient_is_new"] else gift_history(store, user_id, recipient_id=recipient["recipient_id"])
    occasion_gifts = gift_history(store, user_id, occasion=request["occasion"]) if request["occasion"] else []
    values, missing = resolve_fields(request, recipient, recipient_gifts, occasion_gifts, runtime.context.today)

    # Stop condition (decision 1): at most one round of questions, none at all on "just suggest".
    if missing and (state.get("questions_asked", False) or request["just_suggest"]):
        return {"fields": fill_defaults(values, missing), "missing": []}
    return {"fields": values, "missing": missing}


def route_after_check(state: State):
    return "ask" if state["missing"] else "write_header"


QUESTIONS = {
    "occasion": {"text": "לאיזה אירוע המתנה?", "options": ["יום הולדת", "חג", "חתונה", "חנוכת בית", "תודה"]},
    "event_date": {"text": "מתי האירוע?", "options": []},
    "budget": {"text": "מה התקציב בערך?", "options": ["עד 100", "עד 200", "עד 400"]},
    "about": {
        "text": "ספר משהו עליו (תחביב, משהו שהוא אוהב), או איזה סגנון מתנה מחפשים",
        "options": ["שימושי", "חוויה", "מפתיע", "להיט עדכני"],
    },
}


def ask(state: State):
    # On resume this node runs again from its start; building the questions is plain code,
    # so the second run produces exactly the same payload.
    questions = [{"field": f, **QUESTIONS[f]} for f in state["missing"]]
    answer = QuestionsAnswer.model_validate(interrupt({"kind": "questions", "questions": questions}))
    unknown = set(answer.answers) - set(state["missing"])
    if unknown:
        raise ValueError(f"answers for fields that were not asked: {sorted(unknown)}")

    # The answers go back into the conversation, next to their questions, for extract to read.
    asked = AIMessage("\n".join(q["text"] for q in questions))
    lines = [f"{QUESTIONS[f]['text']} {text}" for f, text in answer.answers.items() if text.strip()]
    reply = HumanMessage("\n".join(lines) if lines else "(no answers)")
    return {"messages": [asked, reply], "questions_asked": True}


def request_text(state: State):
    """The resolved request as plain lines for the suggest prompt."""
    fields = state["fields"]
    lines = [f"{name}: {f['value']} (source: {f['source']})" for name, f in fields.items() if f["value"] is not None]
    if state["request"]["style"]:
        lines.append(f"style: {state['request']['style']}")
    lines += [f"stated now: {fact['value']}" for fact in state["learned_facts"]]
    return "\n".join(lines)


HEADER_PROMPT = (
    "Write ONE short Hebrew sentence that starts with 'מתייחס ל' and tells the user which recipient "
    "the answer refers to, based ONLY on the facts below. Do not add any fact that is not listed. "
    "Mention the most identifying facts (relation, interests, what they already have). "
    "Say there is little information (so suggestions are more general) ONLY if 'little information: True'. "
    "If 'new recipient: True', say it is a new recipient. "
    "A 'similar existing recipient' is a DIFFERENT saved person, not the recipient: "
    "do not describe the recipient with its details; only add that a saved recipient with that label exists."
)
MIN_FACTS = 2  # fewer stored facts than this counts as "little information" (initial value, an assumption)


def write_header(state: State, runtime: Runtime[Context]):
    recipient = state["recipient"]
    facts = profile_facts(recipient, runtime.context.today)
    facts += "".join(f"\nstated now: {fact['value']}" for fact in state["learned_facts"])
    # "Little information" is decided here in code, not by the model: in the first
    # live run the model called a profile with interests and past gifts "little information".
    known = sum(len(recipient[k]) for k in ABOUT_KEYS) + len(state["learned_facts"])
    little_info = known < MIN_FACTS
    extra = (
        f"\nnew recipient: {state['recipient_is_new']}"
        f"\nlittle information: {little_info}"
        f"\nsimilar existing recipient: {state['similar_recipient']}"
    )
    response = llm.invoke([SystemMessage(HEADER_PROMPT), ("user", facts + extra)])
    return {"header": response.text}


SUGGEST_PROMPT = (
    "You help the user choose a gift. Search the catalog with search_catalog "
    f"(at most {MAX_SEARCHES} searches), then suggest exactly 3 products from the "
    "results, within the budget. For each: name, price, and one sentence of reasoning based only "
    "on the request and the recipient facts below. Never invent facts "
    "about the recipient. Answer in Hebrew.\n\nRequest:\n{request}\n\nRecipient facts:\n{facts}"
)


def suggest(state: State, runtime: Runtime[Context]):
    # Cap on searches, enforced in code: after MAX_SEARCHES the model is called
    # without tools, so it must answer from the results it already has.
    # (Counts all tool results in the thread; becomes per-round once feedback is added.)
    searches = sum(1 for m in state["messages"] if m.type == "tool")
    model = llm_with_tools if searches < MAX_SEARCHES else llm
    prompt = SUGGEST_PROMPT.format(
        request=request_text(state), facts=profile_facts(state["recipient"], runtime.context.today)
    )
    response = model.invoke([SystemMessage(prompt)] + state["messages"])
    return {"messages": [response]}


# ---------- graph ----------

def build_graph(checkpointer=None, store=None):
    """Store and checkpointer are parameters: SQLite in normal use, in-memory in evaluation."""
    builder = StateGraph(State, context_schema=Context)
    builder.add_node("extract_mention", extract_mention)
    builder.add_node("resolve_recipient", resolve_recipient)
    builder.add_node("extract", extract)
    builder.add_node("check_missing", check_missing)
    builder.add_node("ask", ask)
    builder.add_node("write_header", write_header)
    builder.add_node("suggest", suggest)
    builder.add_node("tools", ToolNode([search_catalog]))
    builder.add_edge(START, "extract_mention")
    builder.add_edge("extract_mention", "resolve_recipient")
    builder.add_edge("resolve_recipient", "extract")
    builder.add_edge("extract", "check_missing")
    # Conditional branch: missing critical fields (and not asked yet) -> ask, otherwise go on.
    builder.add_conditional_edges("check_missing", route_after_check, ["ask", "write_header"])
    builder.add_edge("ask", "extract")
    builder.add_edge("write_header", "suggest")
    # tools_condition: if the last message has tool calls go to "tools", otherwise END.
    builder.add_conditional_edges("suggest", tools_condition)
    builder.add_edge("tools", "suggest")
    return builder.compile(checkpointer=checkpointer, store=store)
