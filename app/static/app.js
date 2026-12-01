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
  const headline = count + " of " + current.length + " current tasks covered";
  return {current, headline, text: headline + " in your records."};
}

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function elementKeepingHyphens(tag, text, className) {
  const node = element(tag, undefined, className);
  for (const part of text.split(/(\S*\w-\w\S*)/)) {
    node.append(/\w-\w/.test(part) ? element("span", part, "nowrap") : part);
  }
  return node;
}

function dateLabel(day) {
  return new Intl.DateTimeFormat("en-US", {
    month: "long", day: "numeric", year: "numeric", timeZone: "UTC",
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
  const primary = task.sources[0];
  const link = element("a", task.agency + " source");
  link.href = primary.url;
  link.title = primary.title;
  link.setAttribute("aria-label", task.agency + " source for " + task.title + ": " + primary.title);
  return link;
}

function sourceList(sources) {
  const items = element("ul");
  for (const source of sources) {
    const link = element("a", source.title);
    link.href = source.url;
    const item = element("li");
    item.append(link, element("span", " · ", "separator"), element("span", "checked " + dateLabel(source.checked), "checked"));
    items.append(item);
  }
  return items;
}

function verdict(status, task) {
  if (status === "check") return "Check with " + task.agency;
  return status === "covered" ? "Covers this task" : "Doesn’t cover this task";
}

function recordDates(item) {
  if (!item.start) return null;
  const from = dateLabel(item.start);
  if (item.end) return from + " to " + dateLabel(item.end);
  return item.duration === "unknown" ? "From " + from + " · end date unknown" : "From " + from + " · no end date";
}

function step(label, ...content) {
  const item = element("li", undefined, "step");
  item.append(element("span", label, "step-label"), ...content);
  return item;
}

function recordStep(item, task) {
  const record = element("div", undefined, "record");
  record.dataset.status = item.status;
  if (item.record) {
    const edit = element("button", "Edit this record", "plain edit-record");
    edit.type = "button";
    edit.dataset.record = item.record;
    edit.setAttribute("aria-label", "Edit " + item.title + " for " + task.title);
    edit.addEventListener("click", () => openEditor(item.record, {element: edit, task: task.id, record: item.record}));
    record.append(edit);
  }
  if (item.title) {
    record.append(element("p", item.title, "record-title"));
    const holder = element("p", "Names " + item.person + " · ", "record-holder");
    holder.append(element("strong", verdict(item.status, task), "verdict"));
    record.append(holder);
  } else {
    record.append(element("p", verdict(item.status, task), "record-holder verdict"));
  }
  record.append(element("p", item.text, "record-finding"));
  const dates = recordDates(item);
  if (dates) record.append(element("p", dates, "record-detail"));
  if (item.matter) record.append(element("p", "Applies to: " + item.matter, "record-detail"));
  if (item.details) record.append(element("p", item.details, "record-detail"));
  return record;
}

function explain(task) {
  const panel = element("div", undefined, "why-panel");
  panel.id = "why-" + task.id;
  const path = element("ol", undefined, "path");
  path.setAttribute("aria-label", "How this answer was reached");
  path.append(
    step("Task", element("p", task.title + " · " + task.agency)),
    step("Requires", element("p", task.authority, "record-title"), element("p", task.who_can_grant.text)),
    step(task.findings.length > 1 ? "Records in your binder" : "Record in your binder",
      ...task.findings.map((item) => recordStep(item, task))),
  );
  if (task.near_miss) {
    const branch = element("div", undefined, "branch");
    branch.append(element("p", "Often confused with this permission", "branch-label"));
    for (const record of task.near_miss.records) {
      branch.append(element("p", record.title + " names " + record.person + ". It doesn’t cover this task."));
    }
    const source = element("a", task.near_miss.source.title);
    source.href = task.near_miss.source.url;
    const cite = element("p");
    cite.append(source);
    branch.append(cite);
    path.lastChild.append(branch);
  }
  if (task.status === "covered") path.append(step("Next step", element("p", task.next_step)));
  path.append(step(task.sources.length > 1 ? "Sources" : "Source", sourceList(task.sources)));
  panel.append(path);
  return panel;
}

function renderTask(task, open, changedLabel) {
  const article = element("article", undefined, "task");
  article.id = "task-" + task.id;
  article.tabIndex = -1;
  article.setAttribute("aria-labelledby", "title-" + task.id);
  const top = element("div", undefined, "task-top");
  const heading = element("div");
  const title = elementKeepingHyphens("h4", task.title);
  title.id = "title-" + task.id;
  heading.append(title);
  if (kindLabels[task.kind]) heading.append(element("span", kindLabels[task.kind], "kind"));
  const outline = task.kind === "current" ? "" : " outline";
  const verdictColumn = element("div", undefined, "verdict-column");
  verdictColumn.append(element("span", badgeText(task), "status " + task.status + outline));
  if (task.status !== "covered") verdictColumn.append(element("span", task.who_can_grant.tag, "grant-tag"));
  if (changedLabel) verdictColumn.append(element("span", "was " + changedLabel, "changed-note"));
  top.append(heading, verdictColumn);
  const reason = task.status === "check" ? "In your records: " + task.reason : task.reason;
  article.append(top, element("p", reason, "reason"));
  if (task.near_miss) {
    const nearMiss = element("p", task.near_miss.text, "near");
    const source = element("a", task.near_miss.source.title);
    source.href = task.near_miss.source.url;
    nearMiss.append(" ", source);
    article.append(nearMiss);
  }
  if (task.status !== "covered") {
    const next = elementKeepingHyphens("p", " " + task.next_step, "reason next-step");
    next.prepend(element("strong", "Next step:"));
    article.append(next);
  }
  const actions = element("div", undefined, "task-actions");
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

function scenarioNote() {
  const subject = state.people.find((person) => person.subject);
  return subject.capacity === "capable"
    ? "Your records show " + subject.name + " can sign. The scenario row shows what would apply if " + subject.name + " could no longer sign."
    : "Your records show " + subject.name + " can no longer sign. The scenario row shows what would apply if " + subject.name + " still could.";
}

function renderTasks() {
  const groups = new Map();
  const scenarioAgencies = new Set(state.tasks.filter((task) => task.kind === "scenario").map((task) => task.agency));
  for (const task of state.tasks) {
    if (!groups.has(task.agency)) {
      const group = element("section", undefined, "agency");
      group.append(element("h3", task.agency));
      if (scenarioAgencies.has(task.agency)) group.append(element("p", scenarioNote(), "scenario-note"));
      groups.set(task.agency, group);
    }
    const openPanel = byId("why-" + task.id);
    groups.get(task.agency).append(renderTask(task, Boolean(openPanel && !openPanel.hidden), changedFrom.get(task.id)));
  }
  byId("task-list").replaceChildren(...groups.values());
  const {current, headline} = coverageSummary();
  const coverage = byId("coverage");
  coverage.replaceChildren(element("strong", headline), " in your records.");
  const uncovered = current.filter((task) => task.status !== "covered");
  if (uncovered.length) coverage.append(" Not covered: ");
  uncovered.forEach((task, index) => {
    const link = elementKeepingHyphens("a", task.title);
    link.href = "#task-" + task.id;
    link.addEventListener("click", (event) => {
      event.preventDefault();
      const row = byId("task-" + task.id);
      row.scrollIntoView({block: "start"});
      row.focus({preventScroll: true});
    });
    coverage.append(index ? "; " : "", link, " (" + task.who_can_grant.tag + ")");
  });
  if (uncovered.length) coverage.append(".");
  if (state.tasks.some((task) => task.kind !== "current")) {
    coverage.append(" Planning and scenario tasks are not counted.");
  }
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

let savedTimer;

function showSaved(text) {
  clearTimeout(savedTimer);
  byId("saved").textContent = text;
  byId("saved").hidden = !text;
  if (text) savedTimer = setTimeout(() => { byId("saved").hidden = true; }, 5000);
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
    showError(byId("load-error"), "The binder could not be opened. Check that the app is still running in your terminal, then try again.");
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
    if (error.status === 412) {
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
  const untimed = !record.time_limited;
  form.elements.end.disabled = untimed;
  const needsConfirmation = !untimed && Boolean(record.end) && !form.elements.end.value;
  byId("open-ended-label").hidden = !needsConfirmation;
  byId("open-ended").required = needsConfirmation;
  byId("open-ended").setCustomValidity(needsConfirmation && !byId("open-ended").checked
    ? "Confirm the record has no end date, or enter its end date." : "");
  if (!needsConfirmation) byId("open-ended").checked = false;
  let hint = "Enter the end date shown in the family record.";
  if (untimed) hint = "This kind of record has no time-based end date.";
  else if (record.duration === "unknown") hint = "The duration is unknown. Leave blank to keep it unknown.";
  else if (!record.end) hint = "Your records show no end date.";
  else if (needsConfirmation) hint = "Confirm the authorization is indefinite before removing its end date.";
  const end = form.elements.end.value;
  if (!untimed && end && end < state.day) {
    hint = "This date is before " + dateLabel(state.day) + ", the evaluation day, so the record will count as ended.";
  }
  byId("date-hint").textContent = hint;
}

function populateRecord() {
  const record = state.records.find((item) => item.id === form.elements.id.value);
  form.elements.person.value = record.person;
  form.elements.status.value = record.status;
  form.elements.end.value = record.end || "";
  form.elements.end.min = record.start || "";
  byId("record-start").textContent = record.start ? "Started " + dateLabel(record.start) + "." : "No start date recorded.";
  byId("open-ended").checked = false;
  updateDuration();
  showError(byId("edit-error"), "");
}

function recordOptions() {
  const people = new Map(state.people.map((person) => [person.id, person.name]));
  const groups = new Map();
  for (const record of state.records) {
    if (!groups.has(record.agency)) groups.set(record.agency, Object.assign(document.createElement("optgroup"), {label: record.agency}));
    groups.get(record.agency).append(new Option(record.title + " — " + people.get(record.person), record.id));
  }
  return [...groups.values()];
}

let returnTo = null;

function openEditor(recordId, origin) {
  returnTo = origin;
  form.elements.id.replaceChildren(...recordOptions());
  form.elements.person.replaceChildren(...state.people.filter((person) => !person.subject).map((person) => new Option(person.name, person.id)));
  form.elements.id.value = recordId || state.records[0].id;
  populateRecord();
  byId("editor").showModal();
}

byId("edit").addEventListener("click", () => openEditor(null, null));
byId("editor").addEventListener("close", () => {
  if (!returnTo || document.contains(returnTo.element)) return;
  const replacement = document.querySelector("#why-" + returnTo.task + " [data-record='" + returnTo.record + "']");
  if (replacement) replacement.focus();
});
form.elements.id.addEventListener("change", populateRecord);
form.elements.end.addEventListener("input", updateDuration);
byId("open-ended").addEventListener("change", updateDuration);
form.addEventListener("input", () => showError(byId("edit-error"), ""));
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const values = Object.fromEntries(new FormData(form));
  values.end = values.end || null;
  values.open_ended = byId("open-ended").checked;
  const record = state.records.find((item) => item.id === values.id);
  if (await save("record", values, byId("edit-error"), "Saved " + record.title + ".")) byId("editor").close();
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
