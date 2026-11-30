"use strict";

const byId = (id) => document.getElementById(id);
const form = byId("record-form");
const badgeLabels = {
  current: {covered: "Covered in your records", gap: "No one in your records"},
  planning: {covered: "Preference in your records", gap: "No preference in your records"},
  scenario: {covered: "Scenario: covered in your records", gap: "Scenario: no one in your records"},
};
const kindLabels = {
  planning: "Planning record · not counted in coverage",
  scenario: "Scenario · not counted in current coverage",
};
let state;
let saving = false;
let changedFrom = new Map();

function badgeText(task) {
  if (task.status !== "check") return badgeLabels[task.kind][task.status];
  return (task.kind === "scenario" ? "Scenario: check with " : "Check with ") + task.agency;
}

function coverageSummary() {
  const current = state.tasks.filter((task) => task.kind === "current");
  const count = current.filter((task) => task.status === "covered").length;
  return {current, count, text: count + " of " + current.length + " current tasks covered in your records."};
}

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function dateLabel(day) {
  return new Intl.DateTimeFormat("en-US", {
    month: "short", day: "numeric", year: "numeric", timeZone: "UTC",
  }).format(new Date(day + "T00:00:00Z"));
}

async function request(path, data) {
  const options = data === undefined ? {cache: "no-store"} : {
    method: "POST",
    headers: {"Content-Type": "application/json", "If-Match": state.revision},
    body: JSON.stringify(data),
  };
  const response = await fetch("/api/" + path, options);
  if (!response.ok) {
    const details = await response.json().catch(() => ({}));
    const error = new Error(typeof details.error === "string" ? details.error : "The server could not complete the request.");
    error.status = response.status;
    throw error;
  }
  return response.json();
}

function officialSource(task) {
  const link = element("a", task.agency + " source");
  link.href = task.url;
  link.title = task.source;
  link.setAttribute("aria-label", task.agency + " source for " + task.title + ": " + task.source);
  return link;
}

function explain(task) {
  const panel = element("div", undefined, "evidence");
  panel.id = "evidence-" + task.id;
  const list = element("dl");
  const entries = [
    ["Agency", task.agency],
    ["Required permission", task.authority],
    ["Who can grant it", task.fix.text],
    ["Evidence in your records", task.evidence],
    ["Next step", task.next_step],
    ["Official guidance", task.source],
    ["Source checked", task.checked ? dateLabel(task.checked) : null],
  ];
  for (const [label, value] of entries) {
    if (!value) continue;
    const detail = element("dd");
    if (Array.isArray(value) && value.length) {
      const items = element("ul");
      for (const item of value) items.append(element("li", item));
      detail.append(items);
    } else {
      detail.textContent = Array.isArray(value) ? "No matching record." : value;
    }
    list.append(element("dt", label), detail);
  }
  panel.append(list);
  return panel;
}

function renderTask(task, open, changedLabel) {
  const article = element("article", undefined, "task");
  article.id = "task-" + task.id;
  article.tabIndex = -1;
  article.setAttribute("aria-labelledby", "title-" + task.id);
  const top = element("div", undefined, "row-top");
  const heading = element("div");
  const title = element("h4", task.title);
  title.id = "title-" + task.id;
  heading.append(title);
  if (kindLabels[task.kind]) heading.append(element("span", kindLabels[task.kind], "kind"));
  if (changedLabel) heading.append(element("span", "Changed from “" + changedLabel + "”", "changed-note"));
  const outline = task.kind === "current" ? "" : " outline";
  top.append(heading, element("span", badgeText(task), "status " + task.status + outline));
  const reason = task.status === "check" ? "In your records: " + task.reason : task.reason;
  article.append(top, element("p", reason, "reason"));
  if (task.near_miss) {
    const nearMiss = element("p", task.near_miss, "near");
    if (task.near_miss_url) {
      const source = element("a", "SSA guidance on future payees");
      source.href = task.near_miss_url;
      nearMiss.append(" ", source);
    }
    article.append(nearMiss);
  }
  if (task.status !== "covered") {
    article.append(element("p", task.fix.text, "reason"), element("p", "Next step: " + task.next_step, "reason"));
  }
  const actions = element("div", undefined, "row-actions");
  const toggle = element("button", "Why?", "why");
  const panel = explain(task);
  panel.hidden = !open;
  toggle.setAttribute("aria-expanded", String(open));
  toggle.setAttribute("aria-controls", panel.id);
  toggle.setAttribute("aria-label", "Why? " + task.title);
  toggle.addEventListener("click", () => {
    panel.hidden = !panel.hidden;
    toggle.setAttribute("aria-expanded", String(!panel.hidden));
  });
  actions.append(toggle, officialSource(task));
  article.append(actions, panel);
  return article;
}

function renderTasks() {
  const groups = new Map();
  for (const task of state.tasks) {
    if (!groups.has(task.agency)) {
      const group = element("section", undefined, "agency");
      group.append(element("h3", task.agency));
      if (task.agency === "IRS") {
        group.append(element("p", "In this demo, Frank can sign for himself. The alternate scenario shows what would change if he lost that capacity.", "scenario-note"));
      }
      groups.set(task.agency, group);
    }
    const openPanel = byId("evidence-" + task.id);
    groups.get(task.agency).append(renderTask(task, Boolean(openPanel && !openPanel.hidden), changedFrom.get(task.id)));
  }
  byId("task-list").replaceChildren(...groups.values());
  const {current, count} = coverageSummary();
  const coverage = byId("coverage");
  coverage.replaceChildren(
    element("strong", count + " of " + current.length + " current tasks covered"),
    document.createTextNode(" in your records."),
  );
  const uncovered = current.filter((task) => task.status !== "covered");
  if (uncovered.length) coverage.append(" Not covered: ");
  uncovered.forEach((task, index) => {
    const link = element("a", task.title);
    link.href = "#task-" + task.id;
    link.addEventListener("click", (event) => {
      event.preventDefault();
      const row = byId("task-" + task.id);
      row.scrollIntoView({block: "start"});
      row.focus({preventScroll: true});
    });
    coverage.append(index ? ", " : "", link);
  });
  if (uncovered.length) coverage.append(".");
  byId("as-of").textContent = "As of " + dateLabel(state.day);
}

function renderPerson(person) {
  const label = element("label", undefined, "person");
  const initial = element("span", person.name.charAt(0), "initial");
  initial.setAttribute("aria-hidden", "true");
  const description = element("span");
  description.append(element("span", person.name, "person-name"),
    element("span", [person.role, person.available ? "Available" : "Unavailable"].filter(Boolean).join(" · "), "person-state"));
  const input = element("input");
  input.id = "available-" + person.id;
  input.type = "checkbox";
  input.setAttribute("role", "switch");
  input.setAttribute("aria-label", person.name + " available");
  input.checked = person.available;
  input.addEventListener("change", async () => {
    const available = input.checked;
    const changed = await save("availability", {id: person.id, available}, byId("people-error"),
      person.name + " is now " + (available ? "available" : "unavailable") + ".");
    if (!changed) input.checked = person.available;
    byId(input.id).focus({preventScroll: true});
  });
  label.append(initial, description, input);
  return label;
}

function render() {
  byId("people").replaceChildren(...state.people.filter((person) => !person.subject).map(renderPerson));
  renderTasks();
  byId("workspace").hidden = false;
}

function showError(target, text) {
  target.textContent = text;
  target.hidden = !text;
}

function clearErrors() {
  for (const id of ["load-error", "people-error", "edit-error", "reset-error"]) showError(byId(id), "");
}

function showSaved(text) {
  byId("saved").textContent = text;
  byId("saved").hidden = !text;
}

async function load() {
  byId("retry").hidden = true;
  showError(byId("load-error"), "");
  byId("load-status").textContent = "Opening the family binder…";
  try {
    state = await request("state");
    changedFrom = new Map();
    clearErrors();
    render();
  } catch (error) {
    showError(byId("load-error"), "The binder could not be opened. Check that the local server is running and try again.");
    byId("retry").hidden = false;
  } finally {
    byId("load-status").textContent = "";
  }
}

async function refreshConflict(errorArea) {
  try {
    state = await request("state");
    changedFrom = new Map();
    render();
    if (byId("editor").open) populateRecord();
    showError(errorArea, "Another tab changed the binder. The latest records are shown. Review them and reapply your change.");
  } catch {
    showError(errorArea, "Another tab changed the binder. Refresh the page to load the latest records before reapplying your change.");
  }
}

async function save(path, data, errorArea, message) {
  if (saving) return false;
  saving = true;
  const controls = Array.from(document.querySelectorAll("#workspace button, #people input, dialog button, dialog input, dialog select")).filter((control) => !control.disabled);
  controls.forEach((control) => { control.disabled = true; });
  showError(errorArea, "");
  try {
    const before = new Map(state.tasks.map((task) => [task.id, {status: task.status, label: badgeText(task)}]));
    state = await request(path, data);
    const moved = state.tasks.filter((task) => before.has(task.id) && before.get(task.id).status !== task.status);
    changedFrom = new Map(moved.map((task) => [task.id, before.get(task.id).label]));
    clearErrors();
    showSaved(message);
    render();
    const changes = moved.map((task) => task.title + " is now " + badgeText(task));
    byId("announcement").textContent = [message, coverageSummary().text,
      changes.length ? "Changed: " + changes.join("; ") + "." : "No task changed status."].join(" ");
    return true;
  } catch (error) {
    showSaved("");
    if (error.status === 409 || error.status === 412) {
      await refreshConflict(errorArea);
    } else {
      showError(errorArea, "Could not save. " + error.message + " Try again.");
    }
    return false;
  } finally {
    controls.forEach((control) => { control.disabled = false; });
    saving = false;
  }
}

function updateDuration() {
  const record = state.records.find((item) => item.id === form.elements.id.value);
  const planning = record.id === "ssa-planning";
  form.elements.end.disabled = planning;
  const needsConfirmation = !planning && Boolean(record.end) && !form.elements.end.value;
  byId("open-ended-label").hidden = !needsConfirmation;
  byId("open-ended").required = needsConfirmation;
  if (!needsConfirmation) byId("open-ended").checked = false;
  let hint = "Enter the end date shown in the family record.";
  if (planning) hint = "SSA advance designation has no time-based expiration.";
  else if (record.duration === "unknown") hint = "The duration is unknown. Leave blank to keep it unknown.";
  else if (!record.end) hint = "Your records show no end date.";
  else if (needsConfirmation) hint = "Confirm the authorization is indefinite before removing its end date.";
  byId("date-hint").textContent = hint;
}

function populateRecord() {
  const record = state.records.find((item) => item.id === form.elements.id.value);
  form.elements.person.value = state.people.find((item) => item.id === record.person || item.name === record.person)?.id || "";
  form.elements.status.value = record.status;
  form.elements.end.value = record.end || "";
  byId("open-ended").checked = false;
  updateDuration();
  showError(byId("edit-error"), "");
}

byId("edit").addEventListener("click", () => {
  form.elements.id.replaceChildren(...state.records.map((record) => new Option(record.title, record.id)));
  form.elements.person.replaceChildren(...state.people.filter((person) => !person.subject).map((person) => new Option(person.name, person.id)));
  populateRecord();
  byId("editor").showModal();
});
form.elements.id.addEventListener("change", populateRecord);
form.elements.end.addEventListener("input", updateDuration);
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const values = Object.fromEntries(new FormData(form));
  values.end = values.end || null;
  const saved = "Saved " + form.elements.id.selectedOptions[0].textContent + ".";
  if (await save("record", values, byId("edit-error"), saved)) byId("editor").close();
});
byId("cancel").addEventListener("click", () => byId("editor").close());
byId("reset").addEventListener("click", () => {
  showError(byId("reset-error"), "");
  byId("reset-dialog").showModal();
});
byId("keep").addEventListener("click", () => byId("reset-dialog").close());
byId("confirm-reset").addEventListener("click", async () => {
  if (await save("reset", {}, byId("reset-error"), "Demo restored to the starting records.")) byId("reset-dialog").close();
});
document.querySelectorAll("dialog").forEach((dialog) => {
  dialog.addEventListener("cancel", (event) => { if (saving) event.preventDefault(); });
});
byId("retry").addEventListener("click", load);
load();
