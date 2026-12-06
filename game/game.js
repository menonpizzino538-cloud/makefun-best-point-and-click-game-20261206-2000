// Emberwick Light -- point-and-click adventure. No libraries, no network.
const DATA = {"hints": [["brass_key", "The desk drawer in the cottage looks stuck -- but not locked."], ["boathouse_open", "The boathouse padlock is brass. Something brass opens it."], ["crank_handle", "Open the boathouse and look inside for the winder's handle."], ["lens_clean", "The lamp-room lens is filmed with salt. A soft cloth will clean it."], ["tank_full", "The fuel tank is empty. The oil can from the cottage fills it."], ["wound", "The winder needs its iron crank handle fitted first."], ["lamp_lit", "Lens clean, tank full, winder wound -- then strike a match at the lamp."]], "items": {"brass_key": {"blurb": "Heavy, salt-pitted, warm from the drawer.", "name": "Brass Key"}, "crank_handle": {"blurb": "Iron, with a wooden grip worn smooth.", "name": "Crank Handle"}, "lens_cloth": {"blurb": "Soft flannel, smelling faintly of vinegar.", "name": "Lens Cloth"}, "matches": {"blurb": "A waxed box, dry inside. Twelve left.", "name": "Matches"}, "oil_can": {"blurb": "Lamp oil, sloshing half-full.", "name": "Oil Can"}, "tide_chart": {"blurb": "High water at 04:40. The boat comes at dawn.", "name": "Tide Chart"}}, "objectives": [["lens_clean", "Clean the great lens"], ["tank_full", "Fill the fuel tank with oil"], ["wound", "Wind the lens round with the crank"], ["lamp_lit", "Light the lamp before dawn"]], "scenes": {"cliff": {"hotspots": [{"fail": "Padlocked. The lock is old and brass -- it wants a brass key.", "flag": "boathouse_open", "id": "boathouse_door", "kind": "use", "label": "Boathouse door", "needs_item": "brass_key", "text": "The brass key turns with a rusty click. The boathouse door swings open.", "x": 22, "y": 58}, {"fail": "The boathouse is locked. Something useful is probably in there.", "id": "crank_handle", "item": "crank_handle", "kind": "take", "label": "Crank handle", "needs_flag": "boathouse_open", "text": "Inside the boathouse, hung on a nail: the iron crank handle for the lamp winder.", "x": 30, "y": 70}, {"id": "tide_post", "item": "tide_chart", "kind": "take", "label": "Tide post", "text": "A tide chart is nailed to the post, ink running in the rain: high water 04:40, boat at dawn. You take it -- the keeper likes the numbers kept.", "x": 62, "y": 60}, {"id": "rowboat", "kind": "examine", "label": "Rowboat", "text": "The rowboat is hauled up and lashed down. No sailing in this weather.", "x": 78, "y": 76}, {"flag": "met_gull", "id": "gull", "kind": "examine", "label": "One-eyed gull", "text": "A one-eyed gull watches you from the signpost. The keeper swears it knows the weather before the barometer does.", "x": 48, "y": 26}, {"id": "star2", "kind": "star", "label": "Something in the rock pool", "star": 2, "text": "In the rock pool, wedged under a stone: a second star chart, damp but readable. Star chart 2 of 3.", "x": 90, "y": 40}, {"id": "path_up", "kind": "travel", "label": "Steps up to the lighthouse", "text": "You climb the ninety-seven steps, rain needling your collar.", "to": "lamp", "x": 50, "y": 12}, {"id": "path_back", "kind": "travel", "label": "Back to the cottage", "text": "You duck back inside, out of the worst of the rain.", "to": "cottage", "x": 12, "y": 88}], "intro": "The path winds down past the boathouse to the rocks. Gulls shout over the surf. The lighthouse stands above you, dark.", "name": "Cliff Path & Boathouse"}, "cottage": {"hotspots": [{"id": "drawer", "item": "brass_key", "kind": "take", "label": "Desk drawer", "text": "The drawer sticks, then gives. Inside: a brass key on a loop of twine.", "x": 18, "y": 62}, {"id": "oil_can", "item": "oil_can", "kind": "take", "label": "Oil can", "text": "You take the oil can. It sloshes, half-full -- enough for one long night.", "x": 68, "y": 66}, {"id": "matches", "item": "matches", "kind": "take", "label": "Matches", "text": "Matches on the mantel, kept waxed against the damp. You pocket the box.", "x": 44, "y": 30}, {"id": "lens_cloth", "item": "lens_cloth", "kind": "take", "label": "Lens cloth", "text": "A folded flannel cloth hangs by the lamp shelf, soft and clean.", "x": 82, "y": 38}, {"flag": "read_note", "id": "note", "kind": "examine", "label": "Keeper's note", "text": "The old keeper's note: 'Lens first, then oil, then wind her up. A dirty lens swallows half the light. -- E.'", "x": 30, "y": 44}, {"id": "lantern", "kind": "examine", "label": "Storm lantern", "text": "The storm lantern is dark and cold. Its glass is smoked from last night.", "x": 56, "y": 52}, {"flag": "petted_cat", "id": "cat", "kind": "examine", "label": "Mackerel the cat", "text": "Mackerel the cat blinks at you, unimpressed, and goes back to sleep on the warmest chair. Somebody has to keep the cottage.", "x": 90, "y": 74}, {"id": "star1", "kind": "star", "label": "Something behind the painting", "star": 1, "text": "Behind the crooked painting: a star chart, pricked with tiny holes. Star chart 1 of 3.", "x": 8, "y": 22}, {"id": "door_out", "kind": "travel", "label": "Door to the cliff path", "text": "You step out into the rain and the wind off the sea.", "to": "cliff", "x": 50, "y": 88}], "intro": "Rain on the roof. The lamp is dark, the kettle is cold, and the logbook says the supply boat reaches the rocks at dawn.", "name": "Keeper's Cottage"}, "lamp": {"hotspots": [{"fail": "The lens is filmed with salt and soot. It needs a soft cloth, not your sleeve.", "flag": "lens_clean", "id": "lens", "kind": "use", "label": "Great lens", "needs_item": "lens_cloth", "text": "You polish the lens until the storm light comes back through it, clean and sharp. The old keeper was right: a dirty lens swallows half the light.", "x": 50, "y": 34}, {"fail": "The fuel tank is empty. The gauge needle rests on E. It needs lamp oil.", "flag": "tank_full", "id": "fuel_tank", "kind": "use", "label": "Fuel tank", "needs_item": "oil_can", "text": "You pour the oil in, slow and steady. The tank gauge rises to FULL.", "x": 20, "y": 66}, {"fail": "The winder has no handle. The socket is square and iron; a crank handle would fit.", "flag": "wound", "id": "winder", "kind": "use", "label": "Winder", "needs_item": "crank_handle", "text": "You fit the crank handle and wind. Click, click, click -- the great lens begins to turn, slow as a waking animal.", "x": 80, "y": 66}, {"fail": "Not yet. The lamp needs a clean lens, a full tank, and a wound winder before a match is any use.", "id": "lamp", "kind": "win", "label": "Light the lamp", "needs_flags": ["lens_clean", "tank_full", "wound"], "needs_item": "matches", "text": "The match catches. The wick takes. The lens gathers the flame and throws it out to sea -- a long white road across the black water. Emberwick Light is burning again.", "x": 50, "y": 58}, {"flag": "read_log", "id": "logbook", "kind": "examine", "label": "Lamp-room logbook", "text": "Last entry, in the old keeper's hand: 'If the light ever goes out, do it in order. Lens. Oil. Wind. Then fire. -- E.'", "x": 68, "y": 82}, {"id": "star3", "kind": "star", "label": "Something behind the brass cage", "star": 3, "text": "Tucked behind the brass cage: the third star chart. The set is complete. Star chart 3 of 3.", "x": 10, "y": 30}, {"id": "stairs_down", "kind": "travel", "label": "Stairs down to the cliff", "text": "You hurry back down the spiral stair.", "to": "cliff", "x": 50, "y": 92}], "intro": "Ninety-seven steps up. The great lens stands dark in its brass cage, the fuel tank empty, the winder still. Dawn is coming.", "name": "Lamp Room"}}, "svg": {"cliff": "<svg viewBox=\"0 0 1000 560\" preserveAspectRatio=\"xMidYMid slice\" aria-hidden=\"true\">\n<rect width=\"1000\" height=\"560\" fill=\"#16222e\"/><rect y=\"330\" width=\"1000\" height=\"230\" fill=\"#0d1b26\"/>\n<path d=\"M0 360 q125 -28 250 0 t250 0 t250 0 t250 0 V560 H0 Z\" fill=\"#12303f\"/>\n<path d=\"M0 410 q125 -24 250 0 t250 0 t250 0 t250 0 V560 H0 Z\" fill=\"#0f2836\"/>\n<path d=\"M0 470 q125 -20 250 0 t250 0 t250 0 t250 0 V560 H0 Z\" fill=\"#0c212d\"/>\n<path d=\"M0 330 L0 560 L420 560 L520 330 Z\" fill=\"#232a26\"/><path d=\"M60 560 L220 330 L300 330 L180 560 Z\" fill=\"#2e3a2c\"/>\n<rect x=\"620\" y=\"240\" width=\"260\" height=\"150\" fill=\"#4a3220\" stroke=\"#2c1d10\" stroke-width=\"5\"/><path d=\"M600 240 L880 240 L830 170 L650 170 Z\" fill=\"#5d3f27\"/>\n<rect x=\"700\" y=\"290\" width=\"100\" height=\"100\" fill=\"#1c120a\" stroke=\"#6b4423\" stroke-width=\"4\"/><circle cx=\"790\" cy=\"340\" r=\"6\" fill=\"#c9a227\"/>\n<rect x=\"120\" y=\"300\" width=\"150\" height=\"60\" rx=\"30\" fill=\"#6b4423\"/><rect x=\"150\" y=\"270\" width=\"90\" height=\"40\" rx=\"12\" fill=\"#7a4a22\"/>\n<path d=\"M700 120 q40 -50 90 -10 q-40 10 -90 10\" fill=\"#e8e4d2\"/><circle cx=\"760\" cy=\"105\" r=\"10\" fill=\"#e8e4d2\"/><circle cx=\"790\" cy=\"100\" r=\"12\" fill=\"#e8e4d2\"/>\n<rect x=\"880\" y=\"80\" width=\"70\" height=\"260\" fill=\"#d8cfc0\"/><rect x=\"868\" y=\"60\" width=\"94\" height=\"34\" fill=\"#8a7a5c\"/><rect x=\"895\" y=\"100\" width=\"40\" height=\"40\" fill=\"#ffd76a\"/>\n<circle cx=\"120\" cy=\"90\" r=\"26\" fill=\"#e8e4d2\" opacity=\"0.85\"/></svg>", "cottage": "<svg viewBox=\"0 0 1000 560\" preserveAspectRatio=\"xMidYMid slice\" aria-hidden=\"true\">\n<rect width=\"1000\" height=\"560\" fill=\"#2b1d12\"/><rect y=\"380\" width=\"1000\" height=\"180\" fill=\"#241608\"/>\n<rect x=\"60\" y=\"90\" width=\"880\" height=\"300\" fill=\"#3a2817\"/><rect x=\"60\" y=\"90\" width=\"880\" height=\"300\" fill=\"none\" stroke=\"#5a3d22\" stroke-width=\"6\"/>\n<rect x=\"120\" y=\"150\" width=\"180\" height=\"240\" fill=\"#1c120a\" stroke=\"#6b4423\" stroke-width=\"4\"/><circle cx=\"210\" cy=\"270\" r=\"8\" fill=\"#c9a227\"/>\n<rect x=\"420\" y=\"180\" width=\"220\" height=\"130\" fill=\"#7a4a22\"/><rect x=\"420\" y=\"180\" width=\"220\" height=\"130\" fill=\"none\" stroke=\"#4a2c12\" stroke-width=\"4\"/>\n<path d=\"M470 180 q10 -60 40 -60 q30 0 40 60\" fill=\"#ff9d2e\"/><path d=\"M485 180 q5 -35 25 -35 q20 0 25 35\" fill=\"#ffd76a\"/>\n<rect x=\"700\" y=\"140\" width=\"200\" height=\"240\" fill=\"#241608\" stroke=\"#6b4423\" stroke-width=\"4\"/><rect x=\"720\" y=\"160\" width=\"160\" height=\"90\" fill=\"#0e1a2e\"/><circle cx=\"800\" cy=\"200\" r=\"18\" fill=\"#e8e4d2\"/>\n<rect x=\"0\" y=\"470\" width=\"1000\" height=\"90\" fill=\"#1a0f06\"/><ellipse cx=\"850\" cy=\"500\" rx=\"90\" ry=\"26\" fill=\"#3a2817\"/><circle cx=\"820\" cy=\"478\" r=\"16\" fill=\"#111\"/><circle cx=\"884\" cy=\"478\" r=\"16\" fill=\"#111\"/>\n<path d=\"M820 462 q15 -18 32 0 q17 -18 32 0\" fill=\"none\" stroke=\"#111\" stroke-width=\"6\"/></svg>", "lamp": "<svg viewBox=\"0 0 1000 560\" preserveAspectRatio=\"xMidYMid slice\" aria-hidden=\"true\">\n<rect width=\"1000\" height=\"560\" fill=\"#101623\"/><rect y=\"430\" width=\"1000\" height=\"130\" fill=\"#0a0e18\"/>\n<rect x=\"330\" y=\"60\" width=\"340\" height=\"380\" rx=\"40\" fill=\"#1c2636\" stroke=\"#8a6d2f\" stroke-width=\"6\"/>\n<ellipse cx=\"500\" cy=\"250\" rx=\"120\" ry=\"150\" fill=\"#2c3e5c\" stroke=\"#c9a227\" stroke-width=\"5\"/>\n<ellipse cx=\"500\" cy=\"250\" rx=\"78\" ry=\"110\" fill=\"#6f86ad\" opacity=\"0.85\"/><ellipse cx=\"500\" cy=\"250\" rx=\"40\" ry=\"70\" fill=\"#dfe9f5\"/>\n<path d=\"M500 250 L1000 150 L1000 350 Z\" fill=\"#ffd76a\" opacity=\"0.14\"/><path d=\"M500 250 L0 150 L0 350 Z\" fill=\"#ffd76a\" opacity=\"0.14\"/>\n<rect x=\"300\" y=\"440\" width=\"400\" height=\"40\" fill=\"#8a6d2f\"/><rect x=\"180\" y=\"480\" width=\"640\" height=\"30\" fill=\"#6b551f\"/>\n<rect x=\"120\" y=\"330\" width=\"120\" height=\"130\" rx=\"10\" fill=\"#3a2c14\" stroke=\"#8a6d2f\" stroke-width=\"4\"/><circle cx=\"180\" cy=\"380\" r=\"26\" fill=\"#1c120a\" stroke=\"#c9a227\" stroke-width=\"3\"/>\n<circle cx=\"820\" cy=\"360\" r=\"46\" fill=\"#3a2c14\" stroke=\"#8a6d2f\" stroke-width=\"5\"/><circle cx=\"820\" cy=\"360\" r=\"12\" fill=\"#c9a227\"/><path d=\"M820 360 L820 322 M820 360 L848 378\" stroke=\"#e8e4d2\" stroke-width=\"4\"/>\n<rect x=\"640\" y=\"430\" width=\"110\" height=\"90\" rx=\"6\" fill=\"#241608\" stroke=\"#6b4423\" stroke-width=\"3\"/><rect x=\"655\" y=\"445\" width=\"80\" height=\"60\" fill=\"#e8e4d2\" opacity=\"0.9\"/>\n<circle cx=\"120\" cy=\"90\" r=\"24\" fill=\"#e8e4d2\" opacity=\"0.8\"/><circle cx=\"880\" cy=\"70\" r=\"16\" fill=\"#e8e4d2\" opacity=\"0.6\"/></svg>"}};
const $ = (s) => document.querySelector(s);
const state = {
  scene: "cottage", inv: [], selected: null, flags: {},
  stars: 0, clicks: 0, hints: 0, won: false, startedAt: Date.now(),
  log: ["Rain on the roof. The lamp is dark, and the supply boat comes at dawn."],
};
const $stage = $("#stage"), $log = $("#log"), $inv = $("#inventory"),
      $obj = $("#objectives"), $toast = $("#toast");

function save() { try { localStorage.setItem("emberwick-save", JSON.stringify(state)); } catch (e) {} }
function load() {
  try {
    const raw = localStorage.getItem("emberwick-save");
    if (!raw) return false;
    const s = JSON.parse(raw);
    if (!s || s.won || !DATA.scenes[s.scene]) return false;
    Object.assign(state, s); state.startedAt = Date.now(); return true;
  } catch (e) { return false; }
}
function say(text) {
  state.log.unshift(text); if (state.log.length > 40) state.log.pop();
  $toast.textContent = text; renderLog();
}
function renderLog() { $log.innerHTML = state.log.map((t) => "<li>" + esc(t) + "</li>").join(""); }
function esc(t) { return t.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
function hasFlag(f) { return !!state.flags[f]; }

function render() {
  const sc = DATA.scenes[state.scene];
  $stage.querySelectorAll("svg.backdrop,.hotspot,#sceneName").forEach((n) => n.remove());
  const name = document.createElement("div"); name.id = "sceneName"; name.textContent = sc.name;
  $stage.appendChild(name);
  const art = document.createElement("div"); art.innerHTML = DATA.svg[state.scene];
  art.firstChild.classList.add("backdrop"); $stage.appendChild(art.firstChild);
  sc.hotspots.forEach((h) => {
    if (h.kind === "take" && state.inv.includes(h.item)) return;
    if (h.kind === "star" && hasFlag("star" + h.star)) return;
    if (h.kind === "use" && hasFlag(h.flag)) return;
    const b = document.createElement("button");
    b.className = "hotspot" + (h.kind === "travel" ? " travel" : "");
    if ((h.kind === "use" || h.kind === "win") && hasFlag(h.flag)) b.classList.add("done");
    b.style.left = h.x + "%"; b.style.top = h.y + "%";
    b.innerHTML = (h.kind === "travel" ? "&#10148; " : "&#9679; ") + "<span class='tip'>" + esc(h.label) + "</span>";
    b.setAttribute("aria-label", h.label);
    b.addEventListener("click", () => onHotspot(h));
    $stage.appendChild(b);
  });
  $inv.innerHTML = state.inv.length ? "" : "<span style='color:#9aa7b8'>Empty pockets. Click things in the scene to pick them up.</span>";
  state.inv.forEach((id) => {
    const it = DATA.items[id];
    const b = document.createElement("button");
    b.className = "inv" + (state.selected === id ? " selected" : "");
    b.textContent = it.name + (state.selected === id ? "  (in hand)" : "");
    b.title = it.blurb;
    b.addEventListener("click", () => {
      state.selected = state.selected === id ? null : id;
      say(state.selected ? "You hold the " + it.name + ". Click something in the scene to use it on." : "You put the " + it.name + " away.");
      render();
    });
    $inv.appendChild(b);
  });
  $obj.innerHTML = DATA.objectives.map(([f, label]) =>
    "<li class='" + (hasFlag(f) ? "done" : "") + "'>" + (hasFlag(f) ? "&#10003; " : "&#9675; ") + esc(label) + "</li>").join("");
  $("#hudClicks").textContent = state.clicks;
  $("#hudStars").textContent = state.stars + " / 3";
  $("#hudScene").textContent = sc.name;
  renderLog(); save();
}

function onHotspot(h) {
  if (state.won) return;
  state.clicks++;
  if (h.kind === "travel") { state.scene = h.to; state.selected = null; say(h.text); render(); return; }
  if (h.kind === "star") {
    state.flags["star" + h.star] = true; state.stars++;
    say(h.text + " (+150 points at the end.)"); render(); return;
  }
  if (h.kind === "take") {
    if (h.needs_flag && !hasFlag(h.needs_flag)) { say(h.fail || "Not yet."); render(); return; }
    state.inv.push(h.item); say(h.text); render(); return;
  }
  if (h.kind === "examine") {
    if (h.flag) state.flags[h.flag] = true;
    say(h.text); render(); return;
  }
  if (h.kind === "use") {
    if (state.selected === h.needs_item) {
      state.flags[h.flag] = true; state.selected = null; say(h.text);
    } else if (state.inv.includes(h.needs_item)) {
      say("You need to hold the " + DATA.items[h.needs_item].name + " first -- click it in your inventory, then click here.");
    } else {
      say(h.fail || "That does not work yet.");
    }
    render(); return;
  }
  if (h.kind === "win") {
    const missing = h.needs_flags.filter((f) => !hasFlag(f));
    if (missing.length) { say(h.fail); render(); return; }
    if (state.selected !== h.needs_item && !state.inv.includes(h.needs_item)) { say("You need matches to light the lamp."); render(); return; }
    state.flags.lamp_lit = true; state.won = true;
    say(h.text); render(); showWin(); return;
  }
}

function nextHint() {
  for (const [flag, text] of DATA.hints) {
    if (flag === "lamp_lit" ? !state.won : !hasFlag(flag) && !state.inv.includes(flag)) { state.hints++; say("Hint: " + text); render(); return; }
  }
  say("Hint: light the lamp -- lens, oil, wind, then fire.");
  render();
}

function score() {
  const optimal = 14;
  const base = 1000 - Math.max(0, state.clicks - optimal) * 10 - state.hints * 100;
  return Math.max(100, base) + state.stars * 150;
}
function showWin() {
  try { localStorage.removeItem("emberwick-save"); } catch (e) {}
  const mins = Math.max(1, Math.round((Date.now() - state.startedAt) / 60000));
  $("#winStats").innerHTML =
    "Clicks: <b>" + state.clicks + "</b> &nbsp; Time: <b>about " + mins + " min</b> &nbsp; Hints: <b>" + state.hints +
    "</b> &nbsp; Star charts: <b>" + state.stars + " / 3</b><br><br>Score: <b style='font-size:26px'>" + score() + "</b>";
  $("#overlay").classList.remove("hidden");
  $("#overlayTitle").textContent = "The Light Is Burning";
  $("#overlayText").textContent = "Dawn breaks over the rocks. Far out at sea, the supply boat turns toward the long white road your lamp lays across the water. Emberwick Light is burning again -- and so, tonight, is your name in the keeper's log.";
}
function restart() {
  try { localStorage.removeItem("emberwick-save"); } catch (e) {}
  Object.assign(state, { scene: "cottage", inv: [], selected: null, flags: {}, stars: 0, clicks: 0, hints: 0, won: false, startedAt: Date.now(), log: ["Rain on the roof. The lamp is dark, and the supply boat comes at dawn."] });
  $("#overlay").classList.add("hidden"); render();
}
$("#hintBtn").addEventListener("click", nextHint);
$("#restartBtn").addEventListener("click", restart);
$("#startBtn").addEventListener("click", () => { $("#overlay").classList.add("hidden"); render(); });
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") { state.selected = null; render(); }
  if (e.key === "h" || e.key === "H") nextHint();
  if (e.key === "r" || e.key === "R") restart();
});
if (!load()) { /* first visit: title overlay stays up */ }
render();
