// Legal Assistant front end. No build step: plain DOM and fetch.
// Flow: form -> draft (model or sample) -> preview -> edit -> check figures -> Download PDF.

const state = {
  form: null,       // the form values the current draft was made from
  document: "",     // the current draft text (edits included)
  mode: "preview",  // or "edit"
};

const $ = (sel) => document.querySelector(sel);
const formEl = $("#agreement-form");

async function api(path, body) {
  const options = body === undefined
    ? {}
    : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) };
  const response = await fetch(path, options);
  if (!response.ok) {
    let detail = response.statusText;
    try {
      const data = await response.json();
      detail = describeError(data.detail);
    } catch { /* not JSON */ }
    const error = new Error(detail);
    error.status = response.status;
    throw error;
  }
  return response;
}

function describeError(detail) {
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail.map((e) => {
      const field = (e.loc || []).filter((p) => p !== "body").join(".");
      return field ? `${field}: ${e.msg}` : e.msg;
    }).join("\n");
  }
  return JSON.stringify(detail);
}

// ---------- form <-> JSON ----------

function readForm() {
  const data = new FormData(formEl);
  const text = (name) => (data.get(name) || "").toString().trim();
  const int = (name) => (text(name) === "" ? null : Number.parseInt(text(name), 10));
  const termKind = text("term_kind");
  return {
    client: { name: text("client.name"), address: text("client.address") },
    consultant: { name: text("consultant.name"), address: text("consultant.address") },
    services: text("services"),
    start_date: text("start_date") || null,
    end_date: termKind === "end_date" ? text("end_date") || null : null,
    term_months: termKind === "months" ? int("term_months") : null,
    fee_model: text("fee_model"),
    fee_amount: text("fee_amount") || null,
    currency: text("currency").toUpperCase(),
    payment_days: int("payment_days"),
    governing_law: text("governing_law"),
    confidentiality: data.get("confidentiality") === "on",
    ip_ownership: text("ip_ownership"),
    termination_notice_days: int("termination_notice_days"),
    extra_instructions: text("extra_instructions"),
    agreement_date: text("agreement_date") || null,
  };
}

function fillForm(values) {
  const set = (name, value) => {
    const el = formEl.elements.namedItem(name);
    if (el) el.value = value ?? "";
  };
  set("client.name", values.client.name);
  set("client.address", values.client.address);
  set("consultant.name", values.consultant.name);
  set("consultant.address", values.consultant.address);
  for (const key of ["services", "start_date", "end_date", "term_months", "fee_model", "fee_amount",
    "currency", "payment_days", "governing_law", "ip_ownership", "termination_notice_days",
    "extra_instructions", "agreement_date"]) {
    set(key, values[key]);
  }
  formEl.elements.namedItem("confidentiality").checked = Boolean(values.confidentiality);
  const kind = values.end_date ? "end_date" : "months";
  for (const radio of formEl.querySelectorAll('input[name="term_kind"]')) radio.checked = radio.value === kind;
  showTermField();
}

function showTermField() {
  const kind = new FormData(formEl).get("term_kind");
  for (const label of formEl.querySelectorAll("[data-term]")) label.hidden = label.dataset.term !== kind;
}

// ---------- drafting ----------

async function makeDraft(path, button) {
  const errorEl = $("#form-error");
  errorEl.textContent = "";
  const values = readForm();
  const buttons = [$("#draft-button"), $("#sample-button")];
  buttons.forEach((b) => { b.disabled = true; });
  const label = button.textContent;
  button.textContent = "Drafting…";
  try {
    const result = await (await api(path, values)).json();
    state.form = values;
    setDocument(result.document);
    showWarnings(result.warnings);
    setMode("preview");
  } catch (err) {
    errorEl.textContent = err.message;
  } finally {
    button.textContent = label;
    buttons.forEach((b) => { b.disabled = false; });
    if ($("#model-status").dataset.drafting === "off") $("#draft-button").disabled = true;
  }
}

function setDocument(text) {
  state.document = text;
  $("#editor").value = text;
  renderPreview();
  $("#check-button").disabled = !text;
  $("#pdf-button").disabled = !text;
}

function renderPreview() {
  const preview = $("#preview");
  preview.replaceChildren();
  const lines = state.document.split("\n");
  let titleDone = false;
  for (const line of lines) {
    if (!line.trim()) continue;
    const p = document.createElement("p");
    p.textContent = line;
    if (!titleDone) {
      p.className = "title";
      titleDone = true;
    } else if (/^\d+\.\s/.test(line)) {
      p.className = "heading";
    }
    preview.append(p);
  }
}

function showWarnings(warnings) {
  const list = $("#warning-list");
  list.replaceChildren(...warnings.map((w) => {
    const li = document.createElement("li");
    li.textContent = w;
    return li;
  }));
  $("#warnings").hidden = warnings.length === 0;
  $("#checked-ok").hidden = warnings.length !== 0;
}

function setMode(mode) {
  if (state.mode === "edit") state.document = $("#editor").value;
  state.mode = mode;
  $("#editor").hidden = mode !== "edit";
  $("#preview").hidden = mode !== "preview";
  $("#tab-preview").setAttribute("aria-selected", String(mode === "preview"));
  $("#tab-edit").setAttribute("aria-selected", String(mode === "edit"));
  if (mode === "preview") renderPreview();
}

function currentText() {
  return state.mode === "edit" ? $("#editor").value : state.document;
}

async function checkFigures() {
  state.document = currentText();
  if (!state.form || !state.document.trim()) return;
  try {
    const result = await (await api("/api/check", { form: state.form, document: state.document })).json();
    showWarnings(result.warnings);
  } catch (err) {
    showWarnings([`Could not check the figures: ${err.message}`]);
  }
}

async function downloadPdf() {
  const button = $("#pdf-button");
  button.disabled = true;
  try {
    await checkFigures();
    const response = await api("/api/pdf", { document: state.document });
    const url = URL.createObjectURL(await response.blob());
    const link = document.createElement("a");
    link.href = url;
    link.download = "consulting-agreement-draft.pdf";
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  } catch (err) {
    $("#form-error").textContent = `PDF failed: ${err.message}`;
  } finally {
    button.disabled = false;
  }
}

async function loadStatus() {
  const el = $("#model-status");
  try {
    const health = await (await api("/api/health")).json();
    el.dataset.drafting = health.drafting;
    if (health.drafting === "off") {
      el.textContent = "Model drafting is off (no API key). The sample draft still works.";
      $("#draft-button").disabled = true;
    } else {
      el.textContent = "Model drafting is on.";
    }
  } catch {
    el.textContent = "Server not reachable.";
  }
}

// ---------- wiring ----------

formEl.addEventListener("submit", (event) => {
  event.preventDefault();
  makeDraft("/api/draft", $("#draft-button"));
});
$("#sample-button").addEventListener("click", () => makeDraft("/api/sample", $("#sample-button")));
$("#fill-example").addEventListener("click", async () => {
  try {
    fillForm(await (await api("/api/example")).json());
  } catch (err) {
    $("#form-error").textContent = err.message;
  }
});
for (const radio of formEl.querySelectorAll('input[name="term_kind"]')) radio.addEventListener("change", showTermField);
$("#tab-preview").addEventListener("click", () => setMode("preview"));
$("#tab-edit").addEventListener("click", () => setMode("edit"));
$("#editor").addEventListener("input", () => { $("#checked-ok").hidden = true; });
$("#check-button").addEventListener("click", checkFigures);
$("#pdf-button").addEventListener("click", downloadPdf);

loadStatus();
