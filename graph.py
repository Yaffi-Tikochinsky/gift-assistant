"""The gift agent graph (Stage A, step 6).

extract_mention -> resolve_recipient -> extract -> check_missing
    -> (missing, not asked yet) ask -> extract           [questions interrupt, one round]
    -> write_header -> suggest
suggest -> (search_catalog call) tools -> suggest        [search loop]
        -> (SubmitSuggestions call) critic
critic  -> (fewer than 3 accepted, under the limit) suggest   [critic loop]
        -> present
present -> (feedback) suggest, new round                 [feedback interrupt, no limit]
        -> (close) closing_gate
closing_gate -> (continue looking) present               [closing interrupt]
             -> save -> END

Only the State fields used so far are defined. The rest of the planned State
(docs/DESIGN.md) is added in later steps, together with the nodes that write them.
"""

import json
import operator
import uuid
from dataclasses import dataclass, field
from datetime import date
from typing import Annotated, Literal

from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, START, StateGraph, add_messages
from langgraph.prebuilt import ToolNode
from langgraph.runtime import Runtime
from langgraph.types import interrupt
from pydantic import BaseModel, Field
from typing_extensions import TypedDict

from catalog import BY_ID, CONSTRAINT_RULES, constraint_codes, search_catalog, violations
from critical import ABOUT_KEYS, OCCASIONS, fill_defaults, resolve_fields
from memory import age, current_relation, find_candidates, gift_history, save_closing

MODEL = "gemini-3.5-flash-lite"
MAX_SEARCHES = 3     # per round of suggest
MAX_REVISIONS = 2    # critic rounds after the first one
CARDS = 3
# Safety net for LangGraph's recursion_limit (node runs per invoke), computed from the loop limits:
# 8 steps before suggest at most (with the questions round), per critic round up to
# MAX_SEARCHES x (suggest + tools) + the submitting suggest + critic, then present.
# (Each resume is a separate invoke with its own count, so feedback rounds do not add up.)
MAX_STEPS = 8 + (MAX_REVISIONS + 1) * (2 * MAX_SEARCHES + 2) + 1
FACT_KINDS = ["interests", "owns", "dislikes", "sizes", "constraint"]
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
    recipient_age: int | None  # computed in code by check_missing; used by search_catalog and the critic
    header: str
    cards: list            # suggestions that passed the critic (kept across critic rounds, reset on feedback)
    critic_issues: list    # why suggestions of the last round were rejected
    revision_count: int    # critic rounds in the current feedback round (limit: MAX_REVISIONS)
    # operator.add as reducer: returned lists are appended (feedback rounds accumulate)
    shown_ids: Annotated[list, operator.add]  # products already shown; search_catalog skips them
    feedback: Annotated[list, operator.add]   # every feedback text, in order
    round_start: int       # index in messages where the current feedback round began (search quota)
    closing: bool          # the user asked to close (button or text); routes present -> closing_gate
    close_from_text: bool  # closing was inferred from free text, so the gate asks to confirm
    saved: dict            # what save wrote to the Store (for the runner and the trace)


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


class StatedFact(BaseModel):
    kind: Literal[tuple(FACT_KINDS)] = Field(
        description="interests (hobbies, likes), owns (already has), dislikes, sizes, constraint (allergy, kosher, vegan)"
    )
    value: str = Field(
        description=f"Short, in the user's language. For kind=constraint use one of {sorted(CONSTRAINT_RULES)} "
        "if it fits, otherwise a short text"
    )


class GiftRequest(BaseModel):
    """Structured output of extract. Only what the user said; nothing is inferred or computed here."""
    occasion: Literal[tuple(OCCASIONS)] | None = Field(description="The occasion, or null if not said")
    event_date: date | None = Field(description="The event date if the user gave one, or null")
    budget_max: float | None = Field(description="Maximum budget in ILS if the user gave an amount, or null")
    style: str | None = Field(description="Requested gift style (e.g. practical, experience, surprising, trendy), or null")
    new_facts: list[StatedFact] = Field(
        description="Facts about the recipient's tastes or life stated by the user. NOT their name or relation "
        "to the user (e.g. 'a friend called X' is not a fact), and not the occasion, budget or style. Empty list if none."
    )
    just_suggest: bool = Field(description="True if the user asked not to be asked questions (e.g. 'just suggest')")


class QuestionsAnswer(BaseModel):
    """Resume value of the 'questions' interrupt: field -> answer text (empty = skipped)."""
    answers: dict[str, str]


class Suggestion(BaseModel):
    catalog_id: str = Field(description="The product id, exactly as returned by search_catalog")
    reason: str = Field(description="One sentence in Hebrew, based only on the request and the recipient facts")


class SubmitSuggestions(BaseModel):
    """Submit the gift suggestions. Use only products returned by search_catalog."""
    suggestions: list[Suggestion]


class ClaimCheck(BaseModel):
    catalog_id: str
    unsupported_claims: list[str] = Field(description="Statements about the recipient that the facts do not support")


class FactCheck(BaseModel):
    checks: list[ClaimCheck]


llm = ChatGoogleGenerativeAI(model=MODEL)  # no temperature: this model ignores it
# tool_choice="any": every turn is a tool call, either a search or the submission.
llm_search_or_submit = llm.bind_tools([search_catalog, SubmitSuggestions], tool_choice="any")
# After the search quota: the only option is to submit.
llm_submit_only = llm.bind_tools([SubmitSuggestions], tool_choice="SubmitSuggestions")
mention_extractor = llm.with_structured_output(RecipientMention)
request_extractor = llm.with_structured_output(GiftRequest)
fact_checker = llm.with_structured_output(FactCheck)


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
    learned = [{**f, "learned_at": today.isoformat(), "source": "user"} for f in data["new_facts"]]
    return {"request": data, "learned_facts": learned}


def check_missing(state: State, runtime: Runtime[Context]):
    store, user_id, request = runtime.store, runtime.context.user_id, state["request"]
    recipient = state["recipient"]
    recipient_gifts = [] if state["recipient_is_new"] else gift_history(store, user_id, recipient_id=recipient["recipient_id"])
    occasion_gifts = gift_history(store, user_id, occasion=request["occasion"]) if request["occasion"] else []
    values, missing = resolve_fields(request, recipient, recipient_gifts, occasion_gifts, runtime.context.today)
    recipient_age = age(recipient, runtime.context.today)[0]

    # Stop condition (decision 1): at most one round of questions, none at all on "just suggest".
    if missing and (state.get("questions_asked", False) or request["just_suggest"]):
        return {"fields": fill_defaults(values, missing), "missing": [], "recipient_age": recipient_age}
    return {"fields": values, "missing": missing, "recipient_age": recipient_age}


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
    lines += [f"stated now: {fact['kind']}: {fact['value']}" for fact in state["learned_facts"]]
    lines += [f"user feedback on earlier suggestions: {text}" for text in state.get("feedback", [])]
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
    facts += "".join(f"\nstated now: {fact['kind']}: {fact['value']}" for fact in state["learned_facts"])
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
    f"(at most {MAX_SEARCHES} searches), then call SubmitSuggestions with the full set of exactly {CARDS} products "
    "from the results, within the budget: keep the already accepted ones and add {needed} NEW products in place "
    "of rejected ones. For each: the product id and one sentence of reasoning in Hebrew, based only "
    "on the request and the recipient facts below. Never invent or stretch facts about the recipient.\n"
    "Already accepted: {accepted}\n\n"
    "Request:\n{request}\n\nRecipient facts:\n{facts}"
)


def suggest(state: State, runtime: Runtime[Context]):
    # Search quota, enforced in code: MAX_SEARCHES per round. When it is used up,
    # the only tool offered is SubmitSuggestions, so the model must submit.
    this_round = state["messages"][state.get("round_start", 0):]
    searches = sum(1 for m in this_round if m.type == "tool" and m.name == "search_catalog")
    quota = MAX_SEARCHES * (state.get("revision_count", 0) + 1)
    model = llm_search_or_submit if searches < quota else llm_submit_only
    cards = state.get("cards", [])
    prompt = SUGGEST_PROMPT.format(
        needed=CARDS - len(cards),
        accepted=[c["catalog_id"] for c in cards] or "none",
        request=request_text(state),
        facts=profile_facts(state["recipient"], runtime.context.today),
    )
    response = model.invoke([SystemMessage(prompt)] + state["messages"])
    return {"messages": [response]}


def route_after_suggest(state: State):
    calls = state["messages"][-1].tool_calls
    if not calls:
        # tool_choice forces a tool call; an answer without one is a model/API failure, not a case to handle.
        raise ValueError("suggest returned no tool call")
    return "critic" if any(c["name"] == "SubmitSuggestions" for c in calls) else "tools"


# ---------- critic ----------

def searched_ids(messages):
    """Ids of every product that search_catalog returned in this conversation."""
    ids = set()
    for m in messages:
        # A search result is a JSON list; error replies ("Unknown category ...") are plain text.
        if m.type == "tool" and m.name == "search_catalog" and m.content.startswith("["):
            ids |= {p["id"] for p in json.loads(m.content)}
    return ids


JUDGE_PROMPT = (
    "You check gift suggestions for invented facts about the RECIPIENT. For each suggestion, list only the "
    "statements in its reason that state or imply something about the recipient (what they like, do, own, need, "
    "or what kind of person they are) and that the recipient facts below do NOT support. "
    "Describing the product itself is never a claim: e.g. 'a best-selling thriller' or 'a 1000-piece puzzle' "
    "describes the product, while 'he loves thrillers' is a claim about the recipient. "
    "Mentions of the occasion or the budget are fine. "
    "Return an empty list when there is no unsupported claim about the recipient.\n\nRecipient facts:\n{facts}"
)


def unsupported_claims(candidates, facts):
    """candidates: list of (Suggestion, product). Returns catalog_id -> list of unsupported claims."""
    if not candidates:
        return {}
    # The product description is given too, so the judge can tell product facts from recipient facts.
    reasons = "\n".join(
        f"- id {s.catalog_id}\n  product: {p['name']}, {p['description']}\n  reason: {s.reason}" for s, p in candidates
    )
    result = fact_checker.invoke([SystemMessage(JUDGE_PROMPT.format(facts=facts)), ("user", reasons)])
    return {c.catalog_id: c.unsupported_claims for c in result.checks}


def critic(state: State, runtime: Runtime[Context]):
    """Objective checks only (decision 2): invented product, hard constraints, delivery, exact repeat
    in code; invented facts by a model-judge. Taste is not checked here."""
    today, recipient, fields = runtime.context.today, state["recipient"], state["fields"]
    last = state["messages"][-1]
    submit = next(c for c in last.tool_calls if c["name"] == "SubmitSuggestions")
    proposed = SubmitSuggestions.model_validate(submit["args"]).suggestions

    cards = list(state.get("cards", []))
    seen = searched_ids(state["messages"])
    given = set()
    if not state["recipient_is_new"]:
        history = gift_history(runtime.store, runtime.context.user_id, recipient_id=recipient["recipient_id"])
        given = {g["catalog_id"] for g in history if g["catalog_id"]}
    event_date = fields["event_date"]["value"]
    days_left = (date.fromisoformat(event_date) - today).days if event_date else None
    codes = constraint_codes(recipient, state["learned_facts"])
    shown = set(state.get("shown_ids", []))

    issues, candidates = [], []
    for s in proposed:
        if s.catalog_id in {c["catalog_id"] for c in cards}:
            # The submission is the full set of 3, so accepted products are expected in it.
            # (Asking for "only the missing ones" failed in live runs: the model kept re-submitting
            # accepted products and the round ended with nothing new.)
            continue
        product = BY_ID.get(s.catalog_id)
        if product is None or s.catalog_id not in seen:
            issues.append({"catalog_id": s.catalog_id, "problem": "not a product returned by search_catalog"})
        elif broken := violations(product, codes, state["recipient_age"]):
            issues.append({"catalog_id": s.catalog_id, "problem": f"breaks hard constraints: {broken}"})
        elif days_left is not None and product["delivery_days"] > days_left:
            issues.append({"catalog_id": s.catalog_id, "problem": f"arrives in {product['delivery_days']} days, event in {days_left}"})
        elif s.catalog_id in given:
            issues.append({"catalog_id": s.catalog_id, "problem": "exact repeat of a gift already given"})
        elif s.catalog_id in shown:
            issues.append({"catalog_id": s.catalog_id, "problem": "already shown in an earlier round"})
        else:
            candidates.append((s, product))

    facts = profile_facts(recipient, today) + "\n" + request_text(state)
    claims = unsupported_claims(candidates, facts)
    budget = fields["budget"]["value"]
    for s, product in candidates:
        if claims.get(s.catalog_id):
            issues.append({"catalog_id": s.catalog_id, "problem": f"unsupported claims: {claims[s.catalog_id]}"})
        elif len(cards) < CARDS:
            warnings = ["over budget"] if budget is not None and product["price_ils"] > budget else []
            cards.append({"catalog_id": s.catalog_id, "name": product["name"], "price_ils": product["price_ils"],
                          "reason": s.reason, "warnings": warnings})

    # Every tool call in the last message must be answered; the answer is the critic's feedback.
    feedback = json.dumps({"accepted": [c["catalog_id"] for c in cards], "rejected": issues,
                           "still_needed": CARDS - len(cards)}, ensure_ascii=False)
    replies = [ToolMessage(feedback if c["name"] == "SubmitSuggestions" else "ignored: submitted in the same turn",
                           tool_call_id=c["id"], name=c["name"]) for c in last.tool_calls]
    return {"cards": cards, "critic_issues": issues, "revision_count": state.get("revision_count", 0) + 1,
            "messages": replies}


def route_after_critic(state: State):
    if len(state["cards"]) >= CARDS or state["revision_count"] > MAX_REVISIONS:
        return "present"
    return "suggest"


# ---------- present, feedback, closing gate, save ----------

class FeedbackAnswer(BaseModel):
    """Resume value of the 'feedback' interrupt. close=True is the close button."""
    close: bool = False
    text: str = ""


class Intent(BaseModel):
    intent: Literal["feedback", "close"] = Field(
        description="'close' if the user is done (chose a gift, bought something else, or gives up); "
        "'feedback' if they want different or changed suggestions"
    )


intent_classifier = llm.with_structured_output(Intent)
INTENT_PROMPT = "The user saw gift suggestions and replied. Classify the reply."


def assumptions(state: State):
    return [{"field": k, **v} for k, v in state["fields"].items() if v["source"] != "message"]


def present(state: State):
    payload = {
        "kind": "feedback", "header": state["header"], "assumptions": assumptions(state), "cards": state["cards"],
        # Decision 6: when fewer than 3 passed, say what blocked them.
        "blocked": state["critic_issues"] if len(state["cards"]) < CARDS else [],
    }
    answer = FeedbackAnswer.model_validate(interrupt(payload))

    # The model call is after the interrupt: on resume it runs once, with the answer.
    if answer.close:
        return {"closing": True, "close_from_text": False}
    if not answer.text.strip():
        raise ValueError("feedback answer has neither close=True nor text")
    intent = intent_classifier.invoke([SystemMessage(INTENT_PROMPT), ("user", answer.text)]).intent
    if intent == "close":
        return {"closing": True, "close_from_text": True, "messages": [HumanMessage(answer.text)]}

    # Feedback: a new round. Shown products are excluded, accepted cards are cleared.
    return {
        "closing": False,
        "messages": [HumanMessage(answer.text)],
        "feedback": [answer.text],
        "shown_ids": [c["catalog_id"] for c in state["cards"]],
        "cards": [], "critic_issues": [], "revision_count": 0,
        "round_start": len(state["messages"]),  # the new HumanMessage is the first of the round
    }


def route_after_present(state: State):
    return "closing_gate" if state["closing"] else "suggest"


class ClosingAnswer(BaseModel):
    """Resume value of the 'closing' interrupt."""
    choice: Literal["card", "other", "none", "continue"]
    catalog_id: str | None = None      # choice == "card"
    other_item: str | None = None      # choice == "other": what was bought instead
    other_amount: float | None = None
    approved_facts: list[int] = []     # indexes into payload["facts"]; only these are saved
    save_recipient: bool = False       # new recipient only
    label: str | None = None           # new recipient: distinguishing label


def closing_gate(state: State):
    recipient = state["recipient"]
    facts = [{"index": i, "kind": f["kind"], "value": f["value"]} for i, f in enumerate(state["learned_facts"])]
    payload = {
        "kind": "closing",
        # Closing inferred from text (not the button): ask to confirm before anything else.
        "confirm": "לסגור את השיחה? אפשר גם להמשיך לחפש." if state.get("close_from_text") else None,
        "cards": state["cards"],
        "choices": ["card", "other", "none", "continue"],
        "facts": facts,
        "new_recipient": state["recipient_is_new"],
        "suggested_label": recipient["label"] if state["recipient_is_new"] else None,
    }
    answer = ClosingAnswer.model_validate(interrupt(payload))

    if answer.choice == "continue":
        return {"closing": False, "close_from_text": False, "saved": {}}
    if answer.choice == "card" and answer.catalog_id not in {c["catalog_id"] for c in state["cards"]}:
        raise ValueError(f"chosen card {answer.catalog_id!r} is not one of the cards")
    if answer.choice == "other" and not answer.other_item:
        raise ValueError("choice 'other' needs other_item")
    if any(i not in range(len(facts)) for i in answer.approved_facts):
        raise ValueError(f"approved_facts out of range: {answer.approved_facts}")
    return {"saved": {"pending": answer.model_dump()}}


def route_after_gate(state: State):
    return "save" if state["saved"].get("pending") else "present"


def save(state: State, runtime: Runtime[Context]):
    """The only node that writes to the Store, and only what the gate approved."""
    decision = state["saved"]["pending"]
    written = save_closing(runtime.store, runtime.context.user_id, runtime.context.today, state, decision)
    return {"saved": written}


def initial_state(text):
    """Input for a new conversation. Keys read through InjectedState must exist from the start."""
    return {"messages": [("user", text)], "shown_ids": [], "feedback": [], "round_start": 0}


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
    builder.add_node("critic", critic)
    builder.add_node("present", present)
    builder.add_node("closing_gate", closing_gate)
    builder.add_node("save", save)
    builder.add_edge(START, "extract_mention")
    builder.add_edge("extract_mention", "resolve_recipient")
    builder.add_edge("resolve_recipient", "extract")
    builder.add_edge("extract", "check_missing")
    # Conditional branch: missing critical fields (and not asked yet) -> ask, otherwise go on.
    builder.add_conditional_edges("check_missing", route_after_check, ["ask", "write_header"])
    builder.add_edge("ask", "extract")
    builder.add_edge("write_header", "suggest")
    # Search loop: a search call -> tools -> back to suggest. A submission -> critic.
    builder.add_conditional_edges("suggest", route_after_suggest, ["tools", "critic"])
    builder.add_edge("tools", "suggest")
    # Critic loop: rejected suggestions -> suggest again (only the missing ones), up to MAX_REVISIONS.
    builder.add_conditional_edges("critic", route_after_critic, ["suggest", "present"])
    # Feedback loop (no limit): feedback -> suggest, a new round; close -> closing gate.
    builder.add_conditional_edges("present", route_after_present, ["suggest", "closing_gate"])
    # Closing gate: "continue looking" -> present again; otherwise save what was approved.
    builder.add_conditional_edges("closing_gate", route_after_gate, ["present", "save"])
    builder.add_edge("save", END)
    return builder.compile(checkpointer=checkpointer, store=store)
