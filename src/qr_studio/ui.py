"""The page shown in the QR Studio tab. Plain controls, no decorative motion.

Typed content lives only in this page's memory: nothing is saved, so a Wi-Fi password is gone
when the tab closes.
"""
from .style import CSS

_PAGE = r"""<!doctype html>
<html><head><meta charset="utf-8"><style>/*STYLE*/
main { max-width: 680px; margin: 0 auto; padding: var(--ol-pad); display: grid; gap: 12px; }
.types { grid-template-columns: repeat(5, minmax(0, 1fr)); margin: 0; }
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px 16px; }
.grid .wide { grid-column: 1 / -1; }
.grid label { display: grid; gap: 4px; font-size: var(--ol-small); color: var(--orca-muted); }
.grid label.check { display: flex; align-items: center; gap: 6px; }
.grid select, .grid input, .grid textarea { min-height: var(--ol-control); border: 1px solid var(--orca-border); border-radius: var(--ol-radius); background: var(--orca-bg); color: var(--orca-fg); padding: 0 6px; font: inherit; }
.grid textarea { padding: 6px; min-height: 60px; resize: vertical; }
.grid .check input { min-height: 0; }
details summary { cursor: pointer; font-size: var(--ol-small); color: var(--orca-muted); margin-top: 8px; }
.password { display: flex; gap: 6px; }
.password input { flex: 1; }
.password button { width: auto; padding: 0 8px; }
#preview { padding: 12px; min-height: 120px; display: grid; place-items: center; }
#preview svg { width: 100%; height: auto; max-height: 300px; display: block; }
#scan.ok { color: var(--ol-ok); }
#scan.bad { color: var(--ol-error); }
#warnings p { margin: 0 0 6px; color: var(--ol-warn); }
#status.error { color: var(--ol-error); }
#howto ol { margin: 6px 0 0; padding-left: 20px; display: grid; gap: 4px; font-size: var(--ol-small); }
[hidden] { display: none !important; }
</style></head>
<body><main>
  <h1>QR Studio</h1>
  <fieldset class="ol-shapes types" id="types" aria-label="Content type"></fieldset>
  <div class="ol-card">
    <div class="grid" id="fields"></div>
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
      <label class="check wide"><input id="single_filament" type="checkbox">One filament, with a pause to swap it</label>
      <label>Plate filament<select id="plate_filament"></select></label>
      <label id="code_filament_label">Code filament<select id="code_filament"></select></label>
      <h2 class="wide keyring_part" id="keyring_title">Keyring</h2>
      <label class="keyring_part">Keyring<select id="keyring"></select></label>
      <label class="keyring_part" id="hole_size_label">Hole size<select id="hole_size"></select></label>
      <label class="keyring_part" id="position_label">Position<select id="position"></select></label>
      <label class="keyring_part">Corners<select id="corners"></select></label>
      <label class="keyring_part" id="corner_radius_label">Corner radius (mm)<input id="corner_radius" type="number"></label>
      <label class="wide">Caption under the code<input id="caption" type="text" maxlength="40" placeholder="Optional, for example Table 4"></label>
    </div>
  </div>
  <div class="ol-preview" id="preview"><span class="ol-muted">Fill in the content and the code appears here.</span></div>
  <div id="scan" class="ol-muted" role="status"></div>
  <div id="warnings"></div>
  <button type="button" class="ol-button" id="add" disabled>Add to plate</button>
  <div id="status" class="ol-muted" role="status"></div>
  <details id="howto"><summary>How to print it</summary>
    <ol>
      <li>Press <b>Add to plate</b>. If OrcaSlicer asks how to load the file, choose <b>Import geometry only</b>: <b>Open as project</b> replaces everything on the plate.</li>
      <li>Two filaments: keep the prime tower on and press <b>Slice plate</b>. The part already carries its filaments and layer settings.</li>
      <li>One filament: press <b>Slice plate</b>, then in the preview drag the layer slider to the layer named above, right-click it and choose <b>Add Pause</b>. Slice again. When the printer pauses, load the dark filament and resume.</li>
      <li>Send the print from OrcaSlicer as usual. Scan the printed code with your phone before you hand it out.</li>
    </ol>
  </details>
</main>
<script>
var el = function (id) { return document.getElementById(id); };
var send = function (m) { window.orca.postMessage(m); };
var DEBOUNCE_MS = 400, SINGLE_CODE_COLOR = "#222222", FALLBACK_COLOR = "#808080";
// a QR code holds at most about 2,900 bytes; the plugin refuses anything too big for the chosen size
var MAX_TEXT_LENGTH = 1500, MAX_FIELD_LENGTH = 300;
var ADDED = "Added to the plate. Next: press Slice plate.";
var ADDED_TO_OCCUPIED = "Sent to OrcaSlicer. If it asks how to load the file, choose Import geometry only: Open as project replaces everything on the plate.";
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
  if (type === "textarea") { label.className = "wide"; input = document.createElement("textarea"); input.maxLength = MAX_TEXT_LENGTH; }
  else if (type === "select") {
    input = document.createElement("select");
    extra.forEach(function (option) { var o = document.createElement("option"); o.value = option[0]; o.textContent = option[1]; input.appendChild(o); });
  } else { input = document.createElement("input"); input.type = type === "password" ? "password" : (type === "checkbox" ? "checkbox" : "text"); if (extra) input.placeholder = extra; if (type !== "checkbox") input.maxLength = MAX_FIELD_LENGTH; }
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
    select.value = keep || String(Math.min(index + 1, filaments.length));
    if (select.selectedIndex < 0) select.selectedIndex = Math.min(index, select.options.length - 1);
  });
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
  if (single) el("style").value = "raised";
  el("style").disabled = single;
  el("face_label").hidden = el("style").value !== "inlay";
  if (el("style").value !== "inlay") el("face").value = "up";
  el("code_filament_label").hidden = single;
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
  var plateColor = colors[p.plate_filament] || FALLBACK_COLOR;
  var codeColor = p.single_filament ? SINGLE_CODE_COLOR : (colors[p.code_filament] || FALLBACK_COLOR);
  el("preview").innerHTML = '<svg viewBox="' + view + '" role="img" aria-label="Part preview, seen from the code side">' +
    '<path fill="' + plateColor + '" stroke="' + FALLBACK_COLOR + '" stroke-width="0.2" fill-rule="evenodd" d="' + join(preview.plate) + '"/>' +
    '<path fill="' + codeColor + '" d="' + join(preview.code) + '"/>' +
    '<path fill="' + codeColor + '" fill-rule="evenodd" d="' + join(preview.caption) + '"/></svg>';
}
function showScan(scan) {
  scanOk = scan.ok;
  el("scan").className = scan.ok ? "ok" : "bad";
  el("scan").textContent = scan.ok
    ? "Scan check: reads OK (version " + scan.version + ", " + scan.modules + "×" + scan.modules + ", " + scan.module_size + " mm modules)"
    : scan.message;
}
function showWarnings(list) {
  el("warnings").innerHTML = "";
  (list || []).forEach(function (text) { var line = document.createElement("p"); line.textContent = text; el("warnings").appendChild(line); });
}
function request() {
  if (waiting) { pending = true; return; }
  waiting = true; pending = false; editedSinceRequest = false;
  send({ cmd: "preview", kind: kind, fields: fields(), params: params() });
}
function changed() {
  scanOk = false; el("add").disabled = true; editedSinceRequest = true;
  clearTimeout(timer);
  timer = setTimeout(request, DEBOUNCE_MS);
}
function answered() { waiting = false; if (pending) request(); }

el("add").addEventListener("click", function () { el("add").disabled = true; status("Building the part..."); send({ cmd: "add", kind: kind, fields: fields(), params: params() }); });
NUMBERS.concat(CHOICES, SLOTS, ["single_filament"]).forEach(function (k) { el(k).addEventListener("change", function () { showControls(); changed(); }); });
// any typing, clearing included, makes the caption the user's: an emptied box means no caption
el("caption").addEventListener("input", function () { captionEdited = true; changed(); });
document.querySelectorAll("input[name=shape]").forEach(function (input) { input.addEventListener("change", function () { useShape(input.value, false); showControls(); changed(); }); });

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
    fillSlots(m.filaments);
    SLOTS.forEach(function (k, index) {
      el(k).value = String(m.default_slots[k]);
      if (el(k).selectedIndex < 0) el(k).selectedIndex = Math.min(index, el(k).options.length - 1);
    });
    el("single_filament").checked = m.filaments.length < 2;
    showControls(); buildFields();
  } else if (m.type === "state") {
    fillSlots(m.filaments);
  } else if (m.type === "preview") {
    draw(m.preview); showScan(m.scan); showWarnings(m.warnings); status("");
    if (editedSinceRequest) scanOk = false;
    el("add").disabled = !scanOk || pending || editedSinceRequest;
    // the suggested caption fills an untouched box; a typed caption is never replaced
    if (!captionEdited) el("caption").value = autoCaption = m.caption_suggestion;
    answered();
  } else if (m.type === "busy") {
    waiting = false; pending = true; setTimeout(request, DEBOUNCE_MS);
  } else if (m.type === "added") {
    el("add").disabled = !scanOk; showWarnings(m.warnings);
    if (m.plate !== "added") status("Saved to " + m.path + ". Open it with File > Import (Ctrl+I).");
    else status(m.plate_had_objects === false ? ADDED : ADDED_TO_OCCUPIED);
  } else if (m.type === "error") {
    el("add").disabled = !scanOk; status(m.message, true);
    if (waiting) { el("scan").textContent = ""; showWarnings([]); scanOk = false; el("add").disabled = true; }
    answered();
  }
});
send({ cmd: "init" });
</script></body></html>
"""

PAGE_HTML = _PAGE.replace("/*STYLE*/", CSS)
