"use strict";

const FIELDS = ["service_id", "name", "duration_min", "price", "available_slot"];
const MAX_DAYS_AHEAD = 30;
const TIMEOUT_MS = 8000;

const $ = (id) => document.getElementById(id);
let services = [];

/* ---------- Data loading ---------- */

// Simple CSV reader. The practice data has no quoted fields or commas inside values.
function parseCSV(text) {
  const lines = text.replace(/^\uFEFF/, "").split(/\r?\n/).filter((line) => line.trim() !== "");
  if (lines.length === 0) throw new Error("The data file is empty.");
  const headers = lines[0].split(",").map((h) => h.trim());
  return lines.slice(1).map((line, i) => {
    const values = line.split(",");
    if (values.length !== headers.length) throw new Error(`Row ${i + 2} has the wrong number of values.`);
    return Object.fromEntries(headers.map((h, n) => [h, values[n].trim()]));
  });
}

// Missing or wrong values are reported, never silently replaced.
function checkRecords(records) {
  if (!Array.isArray(records) || records.length === 0) throw new Error("No service records were found.");
  records.forEach((r, i) => {
    const missing = FIELDS.find((f) => r[f] === undefined || r[f] === null || String(r[f]).trim() === "");
    if (missing) throw new Error(`Record ${i + 1} is missing "${missing}".`);
    if (!(Number(r.duration_min) > 0) || !(Number(r.price) >= 0)) {
      throw new Error(`Record ${i + 1} has an invalid number.`);
    }
  });
  return records;
}

async function loadServices(url) {
  setLoading(true);
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);
  try {
    const response = await fetch(url, { signal: controller.signal, cache: "no-store" });
    if (!response.ok) throw new Error(`Request failed with status ${response.status}.`);
    const records = url.endsWith(".json") ? await response.json() : parseCSV(await response.text());
    services = checkRecords(records);
    fillSelects();
    render();
  } catch (err) {
    services = [];
    fillSelects();
    $("list").replaceChildren();
    $("count").textContent = "";
    const reason = err.name === "AbortError" ? "The request timed out." : err.message;
    const help = location.protocol === "file:" ? " Start a local server (see README.md) instead of double-clicking index.html." : "";
    $("error-text").textContent = `Could not load services. ${reason}${help}`;
    $("error").hidden = false;
  } finally {
    clearTimeout(timer);
    setLoading(false);
  }
}

function setLoading(isLoading) {
  $("loading").hidden = !isLoading;
  if (isLoading) {
    $("error").hidden = true;
    $("confirmation").hidden = true;
  }
  ["reload", "simulate", "source"].forEach((id) => ($(id).disabled = isLoading));
  $("submit").disabled = isLoading || services.length === 0;
}

/* ---------- Listing and filters ---------- */

function fillSelects() {
  const slotFilter = $("slot-filter");
  const chosenSlot = slotFilter.value;
  const slots = [...new Set(services.map((s) => s.available_slot))].sort();
  slotFilter.replaceChildren(new Option("All slots", ""), ...slots.map((s) => new Option(s, s)));
  slotFilter.value = slots.includes(chosenSlot) ? chosenSlot : "";

  const select = $("service");
  const chosen = select.value;
  select.replaceChildren(
    new Option("-- Select a service --", ""),
    ...services.map((s) => new Option(`${s.service_id} - ${s.name}`, s.service_id))
  );
  select.value = services.some((s) => s.service_id === chosen) ? chosen : "";
  showSlot();
}

function render() {
  const query = $("search").value.trim().toLowerCase();
  const slot = $("slot-filter").value;
  const sortKey = $("sort").value;

  const shown = services
    .filter((s) => `${s.service_id} ${s.name}`.toLowerCase().includes(query))
    .filter((s) => !slot || s.available_slot === slot)
    .sort((a, b) =>
      sortKey === "service_id" ? a.service_id.localeCompare(b.service_id) : Number(a[sortKey]) - Number(b[sortKey])
    );

  $("list").replaceChildren(...shown.map(createCard));
  $("count").textContent = shown.length
    ? `Showing ${shown.length} of ${services.length} services`
    : "No services match your search.";
}

function createElement(tag, text, className) {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = text;
  if (className) element.className = className;
  return element;
}

function createCard(service) {
  const card = createElement("li", undefined, "card");
  const details = createElement("dl");
  [
    ["Duration (min)", service.duration_min],
    ["Price", service.price],
    ["Available slot", service.available_slot],
  ].forEach(([label, value]) => details.append(createElement("dt", label), createElement("dd", value)));

  const button = createElement("button", "Book this service");
  button.type = "button";
  button.setAttribute("aria-label", `Book this service: ${service.service_id}`);
  button.addEventListener("click", () => {
    $("service").value = service.service_id;
    $("confirmation").hidden = true;
    setError("service", "");
    showSlot();
    $("customer").focus();
  });

  card.append(createElement("h3", service.name), createElement("p", service.service_id, "id"), details, button);
  return card;
}

/* ---------- Booking form ---------- */

function toDateText(date) {
  const pad = (n) => String(n).padStart(2, "0");
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`;
}

function dateLimits() {
  const today = new Date();
  const last = new Date(today);
  last.setDate(last.getDate() + MAX_DAYS_AHEAD);
  return { min: toDateText(today), max: toDateText(last) };
}

function showSlot() {
  const service = services.find((s) => s.service_id === $("service").value);
  $("slot-info").textContent = service
    ? `Slot: ${service.available_slot} | Duration (min): ${service.duration_min} | Price: ${service.price}`
    : "Select a service to see its slot.";
}

function setError(field, message) {
  $(`${field}-error`).textContent = message;
  $(field).setAttribute("aria-invalid", message ? "true" : "false");
}

function validate() {
  const service = services.find((s) => s.service_id === $("service").value);
  const name = $("customer").value.trim();
  const date = $("date").value;
  const { min, max } = dateLimits();

  const errors = { service: "", customer: "", date: "" };
  if (!service) errors.service = "Please select a service.";

  if (!name) errors.customer = "Please enter a demo name.";
  else if (!/^[A-Za-z ]{2,40}$/.test(name)) errors.customer = "Use 2 to 40 English letters and spaces only.";

  if (!date) errors.date = "Please choose a complete date.";
  else if (date < min) errors.date = "The date cannot be in the past.";
  else if (date > max) errors.date = `The date cannot be more than ${MAX_DAYS_AHEAD} days ahead.`;

  Object.entries(errors).forEach(([field, message]) => setError(field, message));
  const firstInvalid = Object.keys(errors).find((field) => errors[field]);
  if (firstInvalid) {
    $(firstInvalid).focus();
    return null;
  }
  return { service, name, date };
}

function submitBooking(event) {
  event.preventDefault();
  $("confirmation").hidden = true;
  const booking = validate();
  if (!booking) return;

  const button = $("submit");
  button.disabled = true;
  button.textContent = "Booking...";

  // Short delay that imitates a server so the loading state can be seen.
  setTimeout(() => {
    const reference = `DEMO-${Date.now().toString(36).toUpperCase()}`;
    const box = $("confirmation");
    box.replaceChildren(
      createElement("h3", "Demo booking confirmed"),
      createElement("p", `Reference: ${reference}`),
      createElement("p", `${booking.service.service_id} (${booking.service.name}) for ${booking.name}`),
      createElement("p", `Date: ${booking.date} at ${booking.service.available_slot}`),
      createElement("p", "This is a practice booking. Nothing was saved or sent.")
    );
    box.hidden = false;
    $("form").reset();
    showSlot();
    button.textContent = "Confirm booking";
    button.disabled = services.length === 0;
    box.focus();
  }, 600);
}

/* ---------- Start ---------- */

const limits = dateLimits();
$("date").min = limits.min;
$("date").max = limits.max;

$("search").addEventListener("input", render);
$("slot-filter").addEventListener("change", render);
$("sort").addEventListener("change", render);
$("service").addEventListener("change", showSlot);
$("source").addEventListener("change", () => loadServices($("source").value));
$("reload").addEventListener("click", () => loadServices($("source").value));
$("retry").addEventListener("click", () => loadServices($("source").value));
// Safe failure test: asks this same local site for a file that does not exist.
$("simulate").addEventListener("click", () => loadServices("data/missing-file-for-test.csv"));
$("form").addEventListener("submit", submitBooking);

loadServices($("source").value);
