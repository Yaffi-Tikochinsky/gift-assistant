// Basic UI for the gift agent. One render function per interrupt kind (clarify, questions,
// feedback, closing). Each view collects the structured answer and sends it to /api/resume.
// Text from the server is always set with textContent, never innerHTML (model output is not trusted).

const view = document.getElementById("view");
const status = document.getElementById("status");
const tab = document.getElementById("tab"); // the index-card tab names the current step
let threadId = null;

// el("p", {className: "muted"}, "text", childElement, ...)
function el(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  for (const child of children) node.append(child);
  return node;
}

async function call(path, body) {
  status.textContent = "הסוכן חושב... (זה יכול לקחת עד דקה)";
  view.querySelectorAll("button").forEach((b) => (b.disabled = true));
  try {
    const response = await fetch(path, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    if (!response.ok) throw new Error(`${response.status}: ${await response.text()}`);
    const data = await response.json();
    threadId = data.thread_id;
    status.textContent = "";
    data.interrupt ? render(data.interrupt) : renderDone(data.saved);
  } catch (error) {
    status.textContent = "";
    view.append(el("p", { className: "error", textContent: `שגיאה: ${error.message}` }));
    view.querySelectorAll("button").forEach((b) => (b.disabled = false));
  }
}

const resume = (answer) => call("/api/resume", { thread_id: threadId, resume: answer });

function render(payload) {
  view.replaceChildren();
  const renderers = { clarify: renderClarify, questions: renderQuestions, feedback: renderFeedback, closing: renderClosing };
  const tabs = { clarify: "נמען", questions: "פרטים", feedback: "הצעות", closing: "סגירה" };
  if (!renderers[payload.kind]) throw new Error(`unknown interrupt kind: ${payload.kind}`);
  tab.textContent = tabs[payload.kind];
  renderers[payload.kind](payload);
}

function renderStart() {
  threadId = null;
  tab.textContent = "בקשה";
  const text = el("textarea", { id: "request", rows: 3, placeholder: "למשל: מתנת יום הולדת לדני, עד 200 שקל" });
  view.replaceChildren(
    el("h2", { textContent: "למי המתנה, ולאיזה אירוע?" }),
    el("label", { htmlFor: "request", className: "muted", textContent: "כתבו במשפט אחד, הסוכן ישאל רק מה שחסר" }),
    text,
    el("button", { className: "primary", textContent: "התחל", onclick: () => text.value.trim() && call("/api/start", { text: text.value }) }),
  );
}

// "Which Dani?": one button per option, plus "none of these" (a new person)
function renderClarify(p) {
  view.append(el("h2", { textContent: "לאיזה נמען התכוונת?" }));
  for (const option of p.options) {
    view.append(el("button", { className: "option", textContent: option.label, onclick: () => resume({ recipient_id: option.recipient_id }) }));
  }
  view.append(el("button", { className: "option", textContent: "אף אחד מאלה (נמען חדש)", onclick: () => resume({ recipient_id: null }) }));
}

// Missing critical fields: one text input per question, options as suggestions (datalist)
function renderQuestions(p) {
  view.append(el("h2", { textContent: "כמה פרטים שחסרים" }));
  const inputs = {};
  p.questions.forEach((q, i) => {
    const list = el("datalist", { id: `options-${i}` }, ...q.options.map((o) => el("option", { value: o })));
    inputs[q.field] = el("input", { type: "text", placeholder: "אפשר לדלג" });
    inputs[q.field].setAttribute("list", list.id);
    view.append(el("label", {}, el("p", { textContent: q.text }), inputs[q.field], list));
  });
  const answers = () => Object.fromEntries(Object.entries(inputs).map(([field, input]) => [field, input.value]));
  view.append(el("button", { className: "primary", textContent: "שלח", onclick: () => resume({ answers: answers() }) }));
}

// An index card: the tab carries number and price, a warning is a red rubber stamp
function cardElement(card, index) {
  const warnings = card.warnings.length ? el("span", { className: "rubber", textContent: `שימו לב: ${card.warnings.join(", ")}` }) : "";
  return el("div", { className: "card" },
    el("span", { className: "card-tab", textContent: `0${index + 1} · ${card.price_ils} ₪` }),
    el("strong", { textContent: card.name }),
    el("p", { textContent: card.reason }),
    warnings,
  );
}

// The cards: free-text feedback (a new round) or the close button
function renderFeedback(p) {
  view.append(el("p", { textContent: p.header }));
  for (const a of p.assumptions) {
    view.append(el("p", { className: "muted", textContent: `הנחה: ${a.field} = ${a.value ?? "—"} (${a.source})` }));
  }
  p.cards.forEach((card, i) => view.append(cardElement(card, i)));
  if (p.blocked.length) {
    view.append(el("p", { className: "muted", textContent: `לא נמצאו עוד הצעות: ${p.blocked.map((b) => b.problem).join("; ")}` }));
  }
  const text = el("textarea", { rows: 2, placeholder: "משוב, למשל: פחות טכנולוגי" });
  view.append(
    text,
    el("button", { textContent: "שלח משוב", onclick: () => text.value.trim() && resume({ close: false, text: text.value }) }),
    el("button", { className: "primary", textContent: "סגור את השיחה", onclick: () => resume({ close: true }) }),
  );
}

// Closing gate: what was chosen, which facts to save, whether to save a new recipient
function renderClosing(p) {
  view.append(el("h2", { textContent: "סגירת השיחה" }));
  if (p.confirm) view.append(el("p", {}, el("span", { className: "rubber", textContent: p.confirm })));

  const choices = [
    ...p.cards.map((c) => ({ value: `card:${c.catalog_id}`, label: `בחרתי: ${c.name}` })),
    { value: "other", label: "קניתי משהו אחר" },
    { value: "none", label: "סוגר בלי מתנה" },
    { value: "continue", label: "להמשיך לחפש" },
  ];
  const radios = choices.map((c, i) => el("input", { type: "radio", name: "choice", value: c.value, checked: i === 0 }));
  const otherItem = el("input", { type: "text", placeholder: "מה קנית?" });
  const otherAmount = el("input", { type: "number", placeholder: "כמה עלה? (₪)" });
  view.append(el("fieldset", {}, el("legend", { textContent: "מה נבחר?" }),
    ...choices.map((c, i) => el("label", {}, radios[i], ` ${c.label}`, el("br"))),
    el("p", { className: "muted", textContent: "אם קנית משהו אחר:" }), otherItem, otherAmount));

  // Every learned fact is approved separately; only checked ones are saved
  const factBoxes = p.facts.map(() => el("input", { type: "checkbox", checked: true }));
  if (p.facts.length) {
    view.append(el("fieldset", {}, el("legend", { textContent: "עובדות שנלמדו: מה לשמור?" }),
      ...p.facts.map((f, i) => el("label", {}, factBoxes[i], ` ${f.kind}: ${f.value}`, el("br")))));
  }

  const saveRecipient = el("input", { type: "checkbox", checked: true });
  const label = el("input", { type: "text", value: p.suggested_label ?? "" });
  if (p.new_recipient) {
    view.append(el("fieldset", {}, el("legend", { textContent: "נמען חדש" }),
      el("label", {}, saveRecipient, " לשמור את הנמען, בתווית:"), label));
  }

  const submit = () => {
    const choice = radios.find((r) => r.checked).value;
    if (choice === "continue") return resume({ choice: "continue" });
    const answer = {
      choice: choice.startsWith("card:") ? "card" : choice,
      approved_facts: p.facts.filter((_, i) => factBoxes[i].checked).map((f) => f.index),
      save_recipient: p.new_recipient && saveRecipient.checked,
      label: p.new_recipient ? label.value : null,
    };
    if (answer.choice === "card") answer.catalog_id = choice.slice("card:".length);
    if (answer.choice === "other") {
      answer.other_item = otherItem.value;
      answer.other_amount = otherAmount.value ? Number(otherAmount.value) : null;
    }
    resume(answer);
  };
  view.append(el("button", { className: "primary", textContent: "אישור", onclick: submit }));
}

function renderDone(saved) {
  const lines = [];
  if (saved?.gift) lines.push(`נשמרה מתנה: ${saved.gift.item}`);
  if (saved?.facts?.length) lines.push(`נשמרו ${saved.facts.length} עובדות`);
  if (saved?.recipient_id) lines.push("הנמען עודכן בזיכרון");
  tab.textContent = "סגור";
  // a postmark with today's date appears only when something was actually saved
  const postmark = lines.length
    ? el("div", { className: "postmark", ariaHidden: "true" }, el("b", { textContent: "נשמר" }), el("small", { textContent: new Date().toLocaleDateString("he-IL") }))
    : "";
  view.replaceChildren(
    postmark,
    el("h2", { textContent: "השיחה נסגרה" }),
    el("p", { textContent: lines.length ? lines.join(" · ") : "לא נשמר דבר בזיכרון" }),
    el("button", { className: "primary", textContent: "שיחה חדשה", onclick: renderStart }),
  );
}

renderStart();
