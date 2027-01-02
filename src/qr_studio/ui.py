"""The page shown in the QR Studio tab. Plain controls, no decorative motion.

Typed content lives only in this page's memory: nothing is saved, so a Wi-Fi password is gone
when the tab closes. The part and every file made from it do hold the content.
"""
from pathlib import Path

from .style import CSS

ICON_SVG = Path(__file__).with_name("icon.svg").read_text(encoding="utf-8").strip()

_PAGE = r"""<!doctype html>
<html><head><meta charset="utf-8"><style>/*STYLE*/
main { max-width: 680px; margin: 0 auto; padding: var(--ol-pad); display: grid; gap: 12px; }
.column { display: grid; gap: 12px; align-content: start; min-width: 0; }
/* wide enough for two columns: the preview and Add to plate stay in view while the options scroll */
@media (min-width: 900px) {
  main { max-width: 1180px; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 12px 20px; }
  header { grid-column: 1 / -1; }
  .result { position: sticky; top: var(--ol-pad); align-self: start; }
}
header { display: flex; align-items: center; gap: 10px; }
header svg { flex: none; width: 36px; height: 36px; display: block; border-radius: var(--ol-radius); }
header p { margin: 2px 0 0; color: var(--orca-muted); font-size: var(--ol-small); }
.types { grid-template-columns: repeat(5, minmax(0, 1fr)); margin: 0; }
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px 16px; }
.grid .wide { grid-column: 1 / -1; }
.grid label { display: grid; gap: 4px; font-size: var(--ol-small); color: var(--orca-muted); }
.grid label.check { display: flex; align-items: center; gap: 6px; }
.grid select, .grid input, .grid textarea { min-height: var(--ol-control); border: 1px solid var(--orca-border); border-radius: var(--ol-radius); background: var(--orca-bg); color: var(--orca-fg); padding: 0 6px; font: inherit; }
.grid textarea { padding: 6px; min-height: 60px; resize: vertical; }
.grid .check input { min-height: 0; }
.note { margin: 0; font-size: var(--ol-small); }
.ol-card > .note { margin-top: 10px; }
.swatch { display: inline-block; width: 11px; height: 11px; margin-right: 5px; border: 1px solid var(--orca-muted); border-radius: 3px; vertical-align: -1px; }
details summary { cursor: pointer; font-size: var(--ol-small); color: var(--orca-muted); margin-top: 8px; }
.password { display: flex; gap: 6px; }
.password input { flex: 1; }
.password button { width: auto; padding: 0 8px; }
.ol-button:disabled { background: var(--ol-surface-2); color: var(--orca-muted); cursor: default; }
#preview { padding: 12px; min-height: 120px; display: grid; place-items: center; }
#preview svg { width: 100%; height: auto; max-height: 320px; display: block; }
/* mixed with the text color, so the line stays readable in the dark theme too */
#scan.ok { color: color-mix(in srgb, var(--ol-ok) 60%, var(--orca-fg)); }
#scan.bad { color: var(--ol-error); }
#warnings p { margin: 0 0 6px; color: var(--ol-warn); }
#plate_note { font-size: var(--ol-small); }
#status.error { color: var(--ol-error); }
#status.warn { color: var(--ol-warn); }
#howto p { margin: 6px 0 0; font-size: var(--ol-small); }
#howto ol { margin: 6px 0 0; padding-left: 20px; display: grid; gap: 4px; font-size: var(--ol-small); }
[hidden] { display: none !important; }
</style></head>
<body><main>
  <header>/*ICON*/<div><h1>QR Studio</h1><p>Makes a printable QR code for a link, a Wi-Fi login, a contact card and more: a plate, a keychain or a coaster.</p></div></header>
  <div class="column">
  <fieldset class="ol-shapes types" id="types" aria-label="Content type"></fieldset>
  <div class="ol-card">
    <div class="grid" id="fields"></div>
    <p class="note" id="wifi_note" hidden>Anyone who scans this code can join the network: it holds the network name, and the password if there is one. For a code on display, use a guest network.</p>
    <details id="more_box" hidden><summary>More</summary><div class="grid" id="more"></div></details>
  </div>
  <div class="ol-card">
    <fieldset class="ol-shapes" aria-label="Shape">
      <label><input type="radio" name="shape" value="square"><i></i>Square plate</label>
      <label><input type="radio" name="shape" value="keychain"><i></i>Keychain</label>
      <label><input type="radio" name="shape" value="coaster"><i class="circle"></i>Coaster</label>
    </fieldset>
    <div class="grid">
      <label>Code size (mm)<input id="code_width" type="number" step="1"></label>
      <label>Thickness (mm)<input id="thickness" type="number" step="0.2" min="1.2" max="6"></label>
      <label>Style<select id="style"><option value="inlay">Flush inlay</option><option value="raised">Raised modules</option></select></label>
      <label id="face_label">Code faces<select id="face"><option value="up">Up</option><option value="down">Down, on the plate</option></select></label>
      <label class="check wide"><input id="single_filament" type="checkbox">No AMS: swap the filament by hand at a pause</label>
      <p class="note wide" id="one_filament_note" hidden>Your project has one filament. To print with an AMS, add a second one in <b>Prepare</b> and come back to this tab.</p>
      <label><span><i class="swatch" id="plate_filament_color"></i>Plate filament</span><select id="plate_filament"></select></label>
      <label id="code_filament_label"><span><i class="swatch" id="code_filament_color"></i>Code filament</span><select id="code_filament"></select></label>
      <h2 class="wide keyring_part" id="keyring_title">Keyring</h2>
      <label class="keyring_part">Keyring<select id="keyring"></select></label>
      <label class="keyring_part" id="hole_size_label">Hole size<select id="hole_size"></select></label>
      <label class="keyring_part" id="position_label">Position<select id="position"></select></label>
      <label class="keyring_part">Corners<select id="corners"></select></label>
      <label class="keyring_part" id="corner_radius_label">Corner radius (mm)<input id="corner_radius" type="number"></label>
      <label class="wide">Caption under the code<input id="caption" type="text" placeholder="Optional, for example Table 4"></label>
    </div>
  </div>
  </div>
  <div class="column result">
  <div class="ol-preview" id="preview"></div>
  <div id="part_size" class="ol-muted"></div>
  <div id="scan" class="ol-muted" role="status"></div>
  <div id="warnings"></div>
  <div id="plate_note" role="status" hidden></div>
  <button type="button" class="ol-button" id="add" disabled>Add to plate</button>
  <div id="status" class="ol-muted" role="status"></div>
  <details id="howto" open><summary>How to print it</summary>
    <p class="with_ams">For an AMS or another multi-filament setup. To change the filament yourself, tick <b>No AMS: swap the filament by hand at a pause</b>.</p>
    <p class="by_hand" hidden>For a swap by hand: the light plate prints first, the printer pauses, and you load the dark filament for the code.</p>
    <ol>
      <li class="with_ams">In <b>Prepare</b>, pick a printer profile with a 0.4 mm nozzle. Add a light and a dark filament, and give them the colors that are really loaded: the scan check uses those colors.</li>
      <li class="with_ams">Back here, set the light one as <b>Plate filament</b> and the dark one as <b>Code filament</b>.</li>
      <li class="by_hand" hidden>Have a light and a dark filament ready. In <b>Prepare</b>, pick a printer profile with a 0.4 mm nozzle.</li>
      <li class="by_hand" hidden>Check <b>Printer settings &gt; Machine G-code &gt; Pause G-code</b>. If it is empty, the printer will not stop for the swap: fill in the pause command for your printer first.</li>
      <li>Fill in the content and wait for <b>Scan check: reads OK</b>.</li>
      <li>For a first print, start with an empty plate. If you have a project open, save it first.</li>
      <li>Press <b>Add to plate</b>. If OrcaSlicer asks how to load the file, choose <b>Import geometry only</b>: <b>Open as project</b> replaces your project.</li>
      <li>In <b>Prepare</b>, set <b>Bed type</b> to the build plate on your printer. If the part sits on another model, press Shift+A.</li>
      <li class="with_ams">Keep the prime tower on (process settings, <b>Multimaterial</b> tab) and press <b>Slice plate</b>. In <b>Preview</b>, check that the code squares are complete and that the light margin around them is clear. Then print.</li>
      <li class="by_hand" hidden>Press <b>Slice plate</b>. In <b>Preview</b>, drag the layer slider to the layer named above, right-click its handle and choose <b>Add Pause</b>. Slice again, and check that the <b>Pause</b> mark is next to the slider.</li>
      <li class="by_hand" hidden>Load the light filament and print. When the printer pauses, take it out, load the dark one, push it through until the new color comes out clean, and resume.</li>
      <li>Scan the finished print with your phone. The scan check reads the model, not your print.</li>
    </ol>
  </details>
  </div>
</main>
<script>
var el = function (id) { return document.getElementById(id); };
var send = function (m) { window.orca.postMessage(m); };
var DEBOUNCE_MS = 400, STATE_DELAY_MS = 150, OUTLINE_COLOR = "#808080";
// what the scan check assumes for a swap by hand and for a filament whose color OrcaSlicer does not report
var ASSUMED_PLATE_COLOR = "#FFFFFF", ASSUMED_CODE_COLOR = "#222222";
var ADDED = "Added to the plate. Next: in Prepare, set Bed type to the plate on your printer, then press Slice plate.";
var SAVED = "Saved to {path}. Open it with File > Import, set Bed type in Prepare and press Slice plate. The file holds your content and stays there until your next add or the next time you open this tab after a restart.";
var THEN_PAUSE = " After slicing, add the pause at the layer named above and slice again.";
var NO_PAUSE_YET = " Do not print yet: your printer profile has no pause command. Fill in Printer settings > Machine G-code > Pause G-code first. Then slice, add the pause at the layer named above and slice again.";
var ADDED_TO_OCCUPIED = "Sent to OrcaSlicer. If it asks how to load the file, choose Import geometry only. The part lands in the middle of the plate: if it sits on another one, press Shift+A in Prepare to move them apart.";
var OCCUPIED = " Before you add another part, save the project. If OrcaSlicer then asks how to load the file, choose Import geometry only: Open as project replaces your project.";
var EMPTY_PREVIEW = '<span class="ol-muted">Fill in the content and the code appears here.</span>';
var CHECKING = "Checking the code...";
var LABELS = { link: "Link", text: "Text", wifi: "Wi-Fi", contact: "Contact", phone: "Phone", sms: "SMS", email: "Email", location: "Location", event: "Event", social: "Social" };
// [name, label, input kind, extra]; fields marked more go under "More"
var FIELDS = {
  link: [["url", "Link", "text", "https://example.com"]],
  text: [["text", "Text", "textarea"]],
  wifi: [["ssid", "Network name", "text"], ["password", "Password", "password"], ["security", "Security", "select", [["WPA", "WPA/WPA2/WPA3"], ["WEP", "WEP"], ["none", "No password"]]], ["hidden", "Hidden network", "checkbox", null, true]],
  contact: [["name", "Name", "text"], ["phone", "Phone", "tel"], ["email", "Email", "email", null, true], ["org", "Organization", "text", null, true], ["website", "Website", "text", null, true]],
  phone: [["number", "Phone number", "tel", "+1 555 0100"]],
  sms: [["number", "Phone number", "tel"], ["message", "Message", "text"]],
  email: [["address", "Email address", "email"], ["subject", "Subject", "text", null, true], ["body", "Message", "text", null, true]],
  location: [["coordinates", "Latitude, longitude or a map link", "text", "41.0082, 28.9784"]],
  event: [["title", "Title", "text"], ["start", "Starts", "text", "2026-12-31 20:00"], ["end", "Ends", "text", "2026-12-31 23:30", true], ["place", "Place", "text", null, true]],
  social: [["network", "Network", "select", []], ["handle", "Profile name or link", "text", "@yourname"]]
};
var NETWORK_NAMES = { instagram: "Instagram", tiktok: "TikTok", x: "X", youtube: "YouTube", facebook: "Facebook", linkedin: "LinkedIn", github: "GitHub" };
var NUMBERS = ["code_width", "thickness", "hole_size", "corner_radius"], CHOICES = ["style", "face", "keyring", "position", "corners"], SLOTS = ["plate_filament", "code_filament"];
var keyringLimits = null, kind = "link", values = {}, colors = {}, shapeDefaults = {}, shapeRanges = {}, timer = null, waiting = false, pending = false, scanOk = false;
var autoCaption = "", captionEdited = false;
// what OrcaSlicer last reported; the tab stays open for the whole session, so it is asked again on every return
var host = null, stateTimer = null, slotsEdited = false, singleEdited = false, previewRequested = false;
var lastAnswer = null;  // the last add, so its advice can follow a pause command filled in later
var inlayFace = null;  // raised modules always face up; the side picked for the flush inlay comes back with it
var styleBeforeSingle = null;  // swapping by hand forces raised modules; the earlier style comes back afterwards
var editedSinceRequest = false;  // an edit whose preview has not been asked for yet: an older answer must not enable Add

function shape() { var c = document.querySelector("input[name=shape]:checked"); return c ? c.value : "square"; }
function params() {
  // until the user types a caption, the plugin picks the suggested one when it fits
  var p = { shape: shape(), single_filament: el("single_filament").checked, caption: el("caption").value, caption_auto: !captionEdited };
  NUMBERS.forEach(function (k) { p[k] = parseFloat(el(k).value); });
  CHOICES.forEach(function (k) { p[k] = el(k).value; });
  SLOTS.forEach(function (k) { p[k] = parseInt(el(k).value, 10); });
  if (p.single_filament) p.code_filament = p.plate_filament;
  return p;
}
function fields() { return values[kind] || {}; }
function status(text, isError) { el("status").textContent = text || ""; el("status").className = isError ? "error" : "ol-muted"; }

function buildTypes(types) {
  types.forEach(function (t) {
    var label = document.createElement("label"), input = document.createElement("input");
    input.type = "radio"; input.name = "kind"; input.value = t; input.checked = t === kind;
    input.addEventListener("change", function () { kind = t; buildFields(); changed(); });
    label.appendChild(input); label.appendChild(document.createTextNode(LABELS[t] || t));
    el("types").appendChild(label);
  });
}
function control(field) {
  var name = field[0], type = field[2], extra = field[3], stored = fields();
  var label = document.createElement("label"), input;
  if (type === "checkbox") { label.className = "check wide"; }
  if (type === "textarea") { label.className = "wide"; input = document.createElement("textarea"); }
  else if (type === "select") {
    input = document.createElement("select");
    extra.forEach(function (option) { var o = document.createElement("option"); o.value = option[0]; o.textContent = option[1]; input.appendChild(o); });
  // no maxLength: a browser cuts a longer paste without a word, and the cut code would still pass the check
  } else { input = document.createElement("input"); input.type = type === "password" ? "password" : (type === "checkbox" ? "checkbox" : "text"); if (extra) input.placeholder = extra; }
  if (type === "checkbox") input.checked = !!stored[name]; else if (stored[name] !== undefined) input.value = stored[name];
  if (type === "select" && stored[name] === undefined) stored[name] = input.value;
  values[kind] = stored;
  var update = function () { values[kind][name] = type === "checkbox" ? input.checked : input.value; changed(); };
  input.addEventListener("input", update); input.addEventListener("change", update);
  if (type === "checkbox") { label.appendChild(input); label.appendChild(document.createTextNode(field[1])); return label; }
  label.appendChild(document.createTextNode(field[1]));
  if (type === "password") {
    var box = document.createElement("span"), toggle = document.createElement("button");
    box.className = "password"; toggle.type = "button"; toggle.className = "ol-button"; toggle.textContent = "Show";
    toggle.addEventListener("click", function () { var hidden = input.type === "password"; input.type = hidden ? "text" : "password"; toggle.textContent = hidden ? "Hide" : "Show"; });
    box.appendChild(input); box.appendChild(toggle); label.appendChild(box);
  } else { label.appendChild(input); }
  return label;
}
function buildFields() {
  el("fields").innerHTML = ""; el("more").innerHTML = "";
  FIELDS[kind].forEach(function (field) { (field[4] ? el("more") : el("fields")).appendChild(control(field)); });
  el("more_box").hidden = !el("more").children.length;
  el("wifi_note").hidden = kind !== "wifi";
  if (!captionEdited) { el("caption").value = autoCaption = ""; }
}
function fillSlots(filaments) {
  SLOTS.forEach(function (k, index) {
    var select = el(k), keep = select.value;
    select.innerHTML = "";
    filaments.forEach(function (f) {
      colors[f.slot] = f.color;
      var option = document.createElement("option");
      option.value = f.slot; option.textContent = f.slot + ": " + f.name;
      select.appendChild(option);
    });
    select.value = keep;
    if (select.selectedIndex < 0) select.selectedIndex = Math.min(index, select.options.length - 1);
  });
}
function hasSlot(filaments, slot) { return filaments.some(function (f) { return String(f.slot) === slot; }); }
function useHost(next) {
  var before = host;
  host = next;
  if (SLOTS.some(function (k) { return !hasSlot(next.filaments, el(k).value); })) slotsEdited = false;  // the chosen filament is gone
  fillSlots(next.filaments);
  if (!slotsEdited) SLOTS.forEach(function (k) { el(k).value = String(next.default_slots[k]); });
  if (!singleEdited) el("single_filament").checked = next.filaments.length < 2;
  showControls(); showPlateNote();
  if (el("status").className === "warn" && !next.printer.pause_missing) sayAdded(lastAnswer);
  var print = function (h) { return JSON.stringify([h.printer, h.filaments]); };
  if (before && previewRequested && print(before) !== print(next)) recheck();
}
function showPlateNote() {
  var count = host.object_count;
  el("plate_note").hidden = !count;
  el("plate_note").textContent = count ? "Your project already holds " + count + (count === 1 ? " object." : " objects.") + OCCUPIED : "";
}
function askState() {
  if (!host) return;
  clearTimeout(stateTimer);
  stateTimer = setTimeout(function () { send({ cmd: "state" }); }, STATE_DELAY_MS);
}
function fillChoices(id, choices) {
  el(id).innerHTML = "";
  choices.forEach(function (choice) {
    var option = document.createElement("option");
    if (Array.isArray(choice)) { option.value = choice[0]; option.textContent = choice[1]; }
    else { option.value = String(choice); option.textContent = choice + " mm"; }
    el(id).appendChild(option);
  });
}
function useShape(name, keepValues) {
  var range = shapeRanges[name], defaults = shapeDefaults[name];
  el("code_width").min = range[0]; el("code_width").max = range[1];
  var thickness = name === "keychain" && keyringLimits ? keyringLimits.thickness : [1.2, 6];
  el("thickness").min = thickness[0]; el("thickness").max = thickness[1];
  if (!keepValues) { el("code_width").value = defaults[0]; el("thickness").value = defaults[1]; }
}
function showControls() {
  var single = el("single_filament").checked;
  if (single && styleBeforeSingle === null) { styleBeforeSingle = el("style").value; el("style").value = "raised"; }
  if (!single && styleBeforeSingle !== null) { el("style").value = styleBeforeSingle; styleBeforeSingle = null; }
  el("style").disabled = single;
  el("face_label").hidden = el("style").value !== "inlay";
  if (el("style").value !== "inlay") {
    if (inlayFace === null) inlayFace = el("face").value;
    el("face").value = "up";
  } else if (inlayFace !== null) { el("face").value = inlayFace; inlayFace = null; }
  el("code_filament_label").hidden = single;
  el("one_filament_note").hidden = host.filaments.length > 1;
  SLOTS.forEach(function (k) { el(k + "_color").style.background = colors[el(k).value] || "transparent"; });
  el("plate_filament_color").hidden = single;  // the picture then shows the assumed colors, not this one
  document.querySelectorAll(".with_ams").forEach(function (part) { part.hidden = single; });
  document.querySelectorAll(".by_hand").forEach(function (part) { part.hidden = !single; });
  // the shared keyring section belongs to the keychain shape
  var keychain = shape() === "keychain";
  document.querySelectorAll(".keyring_part").forEach(function (part) { part.hidden = !keychain; });
  el("hole_size_label").hidden = !keychain || el("keyring").value === "none";
  el("position_label").hidden = !keychain || el("keyring").value === "none";
  el("corner_radius_label").hidden = !keychain || el("corners").value === "sharp";
}

function path(points) { return "M" + points.map(function (p) { return p[0] + " " + (-p[1]); }).join("L") + "Z"; }
function draw(preview) {
  var p = params(), pad = 1, b = preview.bounds, join = function (loops) { return loops.map(path).join(""); };
  var view = [b[0] - pad, -b[3] - pad, b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad].join(" ");
  var plateColor = (!p.single_filament && colors[p.plate_filament]) || ASSUMED_PLATE_COLOR;
  var codeColor = (!p.single_filament && colors[p.code_filament]) || ASSUMED_CODE_COLOR;
  el("preview").innerHTML = '<svg viewBox="' + view + '" role="img" aria-label="Part preview, seen from the code side">' +
    '<path fill="' + plateColor + '" stroke="' + OUTLINE_COLOR + '" stroke-width="0.2" fill-rule="evenodd" d="' + join(preview.plate) + '"/>' +
    '<path fill="' + codeColor + '" d="' + join(preview.code) + '"/>' +
    '<path fill="' + codeColor + '" fill-rule="evenodd" d="' + join(preview.caption) + '"/></svg>';
  el("part_size").textContent = "Part size: " + (b[2] - b[0]).toFixed(0) + " × " + (b[3] - b[1]).toFixed(0) + " × " + p.thickness + " mm";
}
function showScan(scan) {
  scanOk = scan.ok;
  el("scan").className = scan.ok ? "ok" : "bad";
  el("scan").textContent = scan.ok
    ? "Scan check: reads OK (version " + scan.version + ", " + scan.modules + "×" + scan.modules + ", " + scan.module_size + " mm modules)"
    : scan.message;
}
function sayAdded(answer) {
  lastAnswer = answer;
  var single = el("single_filament").checked, cannotPause = single && host.printer.pause_missing;
  var done = answer.plate !== "added" ? SAVED.replace("{path}", function () { return answer.path; }) : answer.objects_before === 0 ? ADDED : ADDED_TO_OCCUPIED;
  status(done + (cannotPause ? NO_PAUSE_YET : single ? THEN_PAUSE : ""));
  if (cannotPause) el("status").className = "warn";
}
function showWarnings(list) {
  el("warnings").innerHTML = "";
  (list || []).forEach(function (text) { var line = document.createElement("p"); line.textContent = text; el("warnings").appendChild(line); });
}
function request() {
  if (waiting) { pending = true; return; }
  waiting = true; pending = false; editedSinceRequest = false; previewRequested = true;
  send({ cmd: "preview", kind: kind, fields: fields(), params: params() });
}
function changed() { status(""); recheck(); }
function recheck() {
  scanOk = false; el("add").disabled = true; editedSinceRequest = true;
  el("scan").className = "ol-muted"; el("scan").textContent = CHECKING;
  clearTimeout(timer);
  timer = setTimeout(request, DEBOUNCE_MS);
}
function answered() { waiting = false; if (pending) request(); }

SLOTS.forEach(function (k) { el(k).addEventListener("change", function () { slotsEdited = true; }); });
el("single_filament").addEventListener("change", function () { singleEdited = true; });
el("add").addEventListener("click", function () { el("add").disabled = true; status("Building the part..."); send({ cmd: "add", kind: kind, fields: fields(), params: params() }); });
NUMBERS.concat(CHOICES, SLOTS, ["single_filament"]).forEach(function (k) { el(k).addEventListener("change", function () { showControls(); changed(); }); });
// any typing, clearing included, makes the caption the user's: an emptied box means no caption
el("caption").addEventListener("input", function () { captionEdited = true; changed(); });
document.querySelectorAll("input[name=shape]").forEach(function (input) { input.addEventListener("change", function () { useShape(input.value, false); showControls(); changed(); }); });

// filaments, printer and plate can change while another OrcaSlicer tab is open
document.addEventListener("visibilitychange", function () { if (!document.hidden) askState(); });
window.addEventListener("focus", askState);
document.documentElement.addEventListener("mouseenter", askState);

window.orca.onMessage(function (m) {
  if (m.type === "init") {
    var d = m.defaults;
    shapeDefaults = m.shape_defaults; shapeRanges = m.shape_ranges; keyringLimits = m.keyring;
    fillChoices("keyring", m.keyring.keyrings); fillChoices("position", m.keyring.positions);
    fillChoices("corners", m.keyring.corners); fillChoices("hole_size", m.keyring.hole_sizes);
    el("corner_radius").min = m.keyring.corner_radius[0]; el("corner_radius").max = m.keyring.corner_radius[1]; el("corner_radius").step = m.keyring.corner_radius[2];
    FIELDS.social[0][3] = m.social_networks.map(function (n) { return [n, NETWORK_NAMES[n] || n]; });
    buildTypes(m.types);
    document.querySelector("input[name=shape][value=" + d.shape + "]").checked = true;
    useShape(d.shape, false);
    CHOICES.forEach(function (k) { el(k).value = d[k]; });
    el("hole_size").value = String(d.hole_size); el("corner_radius").value = d.corner_radius;
    host = null;
    useHost(m.host); buildFields();
  } else if (m.type === "state") {
    useHost(m.host);
  } else if (m.type === "refresh") {
    askState();
  } else if (m.type === "preview") {
    draw(m.preview); showScan(m.scan); showWarnings(m.warnings);
    if (el("status").className === "error") status("");  // the advice of the last add stays until the next edit
    if (editedSinceRequest) scanOk = false;
    el("add").disabled = !scanOk || pending || editedSinceRequest;
    // the suggested caption fills an untouched box; a typed caption is never replaced
    if (!captionEdited) el("caption").value = autoCaption = m.caption_suggestion;
    answered();
  } else if (m.type === "busy") {
    waiting = false; pending = true; setTimeout(request, DEBOUNCE_MS);
  } else if (m.type === "added") {
    el("add").disabled = !scanOk; showWarnings(m.warnings);
    sayAdded(m);
  } else if (m.type === "error") {
    el("add").disabled = !scanOk; status(m.message, true);
    if (waiting) { el("preview").innerHTML = EMPTY_PREVIEW; el("part_size").textContent = ""; el("scan").textContent = ""; showWarnings([]); scanOk = false; el("add").disabled = true; }
    answered();
  }
});
el("preview").innerHTML = EMPTY_PREVIEW;
send({ cmd: "init" });
</script></body></html>
"""

PAGE_HTML = _PAGE.replace("/*STYLE*/", CSS).replace("/*ICON*/", ICON_SVG)
