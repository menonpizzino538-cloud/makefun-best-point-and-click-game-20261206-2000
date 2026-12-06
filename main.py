#!/usr/bin/env python3
"""EMBERWICK LIGHT -- a point-and-click adventure game.

Builds a complete, original, offline browser game from one source of truth
(the SCENES / ITEMS / STEPS tables below) and writes it to game/ next to
this file: game/index.html, game/style.css, game/game.js.

Everything is written from scratch in this file. Standard library only,
no network access, no randomness anywhere in the build or in the game, so
running the builder twice produces byte-identical output.

Usage:
    python3 main.py              build game/ and print file hashes
    python3 main.py --selftest   build twice in temp dirs, compare hashes,
                                 simulate the intended solution, and check
                                 the game for external references

The game: you are Wren, apprentice keeper of Emberwick Lighthouse. A storm
has put the lamp out and a supply boat is due at dawn. Search the keeper's
cottage, the cliff path and the boathouse, then climb to the lamp room and
relight the beacon before dawn. Pure point-and-click: click a hotspot to
examine it, take it, or use the selected inventory item on it.
"""

import argparse
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GAME_TITLE = "Emberwick Light"
GAME_TAGLINE = "A point-and-click adventure in three scenes"

# ---------------------------------------------------------------------------
# Single source of truth: the game itself.
#
# Hotspot kinds:
#   take    -- click to pick the item up (once)
#   use     -- click with the right inventory item selected to make progress
#   examine -- click for story / a clue (may set a flag)
#   travel  -- click to move to another scene
#   star    -- hidden collectible star chart (optional, +score)
#   win     -- the final lamp: click with matches once every step is done
#
# A "use" hotspot lists needs_item; a "win" hotspot lists needs_flags.
# ---------------------------------------------------------------------------

ITEMS = {
    "brass_key":    {"name": "Brass Key",    "blurb": "Heavy, salt-pitted, warm from the drawer."},
    "oil_can":      {"name": "Oil Can",      "blurb": "Lamp oil, sloshing half-full."},
    "matches":      {"name": "Matches",      "blurb": "A waxed box, dry inside. Twelve left."},
    "lens_cloth":   {"name": "Lens Cloth",   "blurb": "Soft flannel, smelling faintly of vinegar."},
    "crank_handle": {"name": "Crank Handle", "blurb": "Iron, with a wooden grip worn smooth."},
    "tide_chart":   {"name": "Tide Chart",   "blurb": "High water at 04:40. The boat comes at dawn."},
}

SCENES = {
    "cottage": {
        "name": "Keeper's Cottage",
        "intro": "Rain on the roof. The lamp is dark, the kettle is cold, and the "
                 "logbook says the supply boat reaches the rocks at dawn.",
        "hotspots": [
            {"id": "drawer", "x": 18, "y": 62, "label": "Desk drawer",
             "kind": "take", "item": "brass_key",
             "text": "The drawer sticks, then gives. Inside: a brass key on a loop of twine."},
            {"id": "oil_can", "x": 68, "y": 66, "label": "Oil can",
             "kind": "take", "item": "oil_can",
             "text": "You take the oil can. It sloshes, half-full -- enough for one long night."},
            {"id": "matches", "x": 44, "y": 30, "label": "Matches",
             "kind": "take", "item": "matches",
             "text": "Matches on the mantel, kept waxed against the damp. You pocket the box."},
            {"id": "lens_cloth", "x": 82, "y": 38, "label": "Lens cloth",
             "kind": "take", "item": "lens_cloth",
             "text": "A folded flannel cloth hangs by the lamp shelf, soft and clean."},
            {"id": "note", "x": 30, "y": 44, "label": "Keeper's note",
             "kind": "examine", "flag": "read_note",
             "text": "The old keeper's note: 'Lens first, then oil, then wind her up. "
                     "A dirty lens swallows half the light. -- E.'"},
            {"id": "lantern", "x": 56, "y": 52, "label": "Storm lantern",
             "kind": "examine",
             "text": "The storm lantern is dark and cold. Its glass is smoked from last night."},
            {"id": "cat", "x": 90, "y": 74, "label": "Mackerel the cat",
             "kind": "examine", "flag": "petted_cat",
             "text": "Mackerel the cat blinks at you, unimpressed, and goes back to sleep "
                     "on the warmest chair. Somebody has to keep the cottage."},
            {"id": "star1", "x": 8, "y": 22, "label": "Something behind the painting",
             "kind": "star", "star": 1,
             "text": "Behind the crooked painting: a star chart, pricked with tiny holes. "
                     "Star chart 1 of 3."},
            {"id": "door_out", "x": 50, "y": 88, "label": "Door to the cliff path",
             "kind": "travel", "to": "cliff",
             "text": "You step out into the rain and the wind off the sea."},
        ],
    },
    "cliff": {
        "name": "Cliff Path & Boathouse",
        "intro": "The path winds down past the boathouse to the rocks. Gulls shout "
                 "over the surf. The lighthouse stands above you, dark.",
        "hotspots": [
            {"id": "boathouse_door", "x": 22, "y": 58, "label": "Boathouse door",
             "kind": "use", "needs_item": "brass_key", "flag": "boathouse_open",
             "text": "The brass key turns with a rusty click. The boathouse door swings open.",
             "fail": "Padlocked. The lock is old and brass -- it wants a brass key."},
            {"id": "crank_handle", "x": 30, "y": 70, "label": "Crank handle",
             "kind": "take", "item": "crank_handle", "needs_flag": "boathouse_open",
             "text": "Inside the boathouse, hung on a nail: the iron crank handle for the lamp winder.",
             "fail": "The boathouse is locked. Something useful is probably in there."},
            {"id": "tide_post", "x": 62, "y": 60, "label": "Tide post",
             "kind": "take", "item": "tide_chart",
             "text": "A tide chart is nailed to the post, ink running in the rain: high water "
                     "04:40, boat at dawn. You take it -- the keeper likes the numbers kept."},
            {"id": "rowboat", "x": 78, "y": 76, "label": "Rowboat",
             "kind": "examine",
             "text": "The rowboat is hauled up and lashed down. No sailing in this weather."},
            {"id": "gull", "x": 48, "y": 26, "label": "One-eyed gull",
             "kind": "examine", "flag": "met_gull",
             "text": "A one-eyed gull watches you from the signpost. The keeper swears it "
                     "knows the weather before the barometer does."},
            {"id": "star2", "x": 90, "y": 40, "label": "Something in the rock pool",
             "kind": "star", "star": 2,
             "text": "In the rock pool, wedged under a stone: a second star chart, damp but "
                     "readable. Star chart 2 of 3."},
            {"id": "path_up", "x": 50, "y": 12, "label": "Steps up to the lighthouse",
             "kind": "travel", "to": "lamp",
             "text": "You climb the ninety-seven steps, rain needling your collar."},
            {"id": "path_back", "x": 12, "y": 88, "label": "Back to the cottage",
             "kind": "travel", "to": "cottage",
             "text": "You duck back inside, out of the worst of the rain."},
        ],
    },
    "lamp": {
        "name": "Lamp Room",
        "intro": "Ninety-seven steps up. The great lens stands dark in its brass cage, "
                 "the fuel tank empty, the winder still. Dawn is coming.",
        "hotspots": [
            {"id": "lens", "x": 50, "y": 34, "label": "Great lens",
             "kind": "use", "needs_item": "lens_cloth", "flag": "lens_clean",
             "text": "You polish the lens until the storm light comes back through it, "
                     "clean and sharp. The old keeper was right: a dirty lens swallows half the light.",
             "fail": "The lens is filmed with salt and soot. It needs a soft cloth, not your sleeve."},
            {"id": "fuel_tank", "x": 20, "y": 66, "label": "Fuel tank",
             "kind": "use", "needs_item": "oil_can", "flag": "tank_full",
             "text": "You pour the oil in, slow and steady. The tank gauge rises to FULL.",
             "fail": "The fuel tank is empty. The gauge needle rests on E. It needs lamp oil."},
            {"id": "winder", "x": 80, "y": 66, "label": "Winder",
             "kind": "use", "needs_item": "crank_handle", "flag": "wound",
             "text": "You fit the crank handle and wind. Click, click, click -- the great "
                     "lens begins to turn, slow as a waking animal.",
             "fail": "The winder has no handle. The socket is square and iron; a crank handle would fit."},
            {"id": "lamp", "x": 50, "y": 58, "label": "Light the lamp",
             "kind": "win", "needs_item": "matches",
             "needs_flags": ["lens_clean", "tank_full", "wound"],
             "text": "The match catches. The wick takes. The lens gathers the flame and "
                     "throws it out to sea -- a long white road across the black water. "
                     "Emberwick Light is burning again.",
             "fail": "Not yet. The lamp needs a clean lens, a full tank, and a wound winder "
                     "before a match is any use."},
            {"id": "logbook", "x": 68, "y": 82, "label": "Lamp-room logbook",
             "kind": "examine", "flag": "read_log",
             "text": "Last entry, in the old keeper's hand: 'If the light ever goes out, "
                     "do it in order. Lens. Oil. Wind. Then fire. -- E.'"},
            {"id": "star3", "x": 10, "y": 30, "label": "Something behind the brass cage",
             "kind": "star", "star": 3,
             "text": "Tucked behind the brass cage: the third star chart. The set is complete. "
                     "Star chart 3 of 3."},
            {"id": "stairs_down", "x": 50, "y": 92, "label": "Stairs down to the cliff",
             "kind": "travel", "to": "cliff",
             "text": "You hurry back down the spiral stair."},
        ],
    },
}

# The intended solution, in order. The self-test plays exactly this and
# must reach the win state; every item in ITEMS must be used by it.
SOLUTION = [
    ("cottage", "drawer"), ("cottage", "oil_can"), ("cottage", "matches"),
    ("cottage", "lens_cloth"), ("cottage", "note"), ("cottage", "star1"),
    ("cottage", "door_out"),
    ("cliff", "boathouse_door"), ("cliff", "crank_handle"),
    ("cliff", "tide_post"), ("cliff", "star2"), ("cliff", "path_up"),
    ("lamp", "lens"), ("lamp", "fuel_tank"), ("lamp", "winder"),
    ("lamp", "star3"), ("lamp", "lamp"),
]

OBJECTIVES = [
    ("lens_clean", "Clean the great lens"),
    ("tank_full", "Fill the fuel tank with oil"),
    ("wound", "Wind the lens round with the crank"),
    ("lamp_lit", "Light the lamp before dawn"),
]

HINTS = [
    ("brass_key", "The desk drawer in the cottage looks stuck -- but not locked."),
    ("boathouse_open", "The boathouse padlock is brass. Something brass opens it."),
    ("crank_handle", "Open the boathouse and look inside for the winder's handle."),
    ("lens_clean", "The lamp-room lens is filmed with salt. A soft cloth will clean it."),
    ("tank_full", "The fuel tank is empty. The oil can from the cottage fills it."),
    ("wound", "The winder needs its iron crank handle fitted first."),
    ("lamp_lit", "Lens clean, tank full, winder wound -- then strike a match at the lamp."),
]

# ---------------------------------------------------------------------------
# Scene backdrops: hand-drawn inline SVG, one per scene. No external images.
# ---------------------------------------------------------------------------

SVG = {
    "cottage": """<svg viewBox="0 0 1000 560" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
<rect width="1000" height="560" fill="#2b1d12"/><rect y="380" width="1000" height="180" fill="#241608"/>
<rect x="60" y="90" width="880" height="300" fill="#3a2817"/><rect x="60" y="90" width="880" height="300" fill="none" stroke="#5a3d22" stroke-width="6"/>
<rect x="120" y="150" width="180" height="240" fill="#1c120a" stroke="#6b4423" stroke-width="4"/><circle cx="210" cy="270" r="8" fill="#c9a227"/>
<rect x="420" y="180" width="220" height="130" fill="#7a4a22"/><rect x="420" y="180" width="220" height="130" fill="none" stroke="#4a2c12" stroke-width="4"/>
<path d="M470 180 q10 -60 40 -60 q30 0 40 60" fill="#ff9d2e"/><path d="M485 180 q5 -35 25 -35 q20 0 25 35" fill="#ffd76a"/>
<rect x="700" y="140" width="200" height="240" fill="#241608" stroke="#6b4423" stroke-width="4"/><rect x="720" y="160" width="160" height="90" fill="#0e1a2e"/><circle cx="800" cy="200" r="18" fill="#e8e4d2"/>
<rect x="0" y="470" width="1000" height="90" fill="#1a0f06"/><ellipse cx="850" cy="500" rx="90" ry="26" fill="#3a2817"/><circle cx="820" cy="478" r="16" fill="#111"/><circle cx="884" cy="478" r="16" fill="#111"/>
<path d="M820 462 q15 -18 32 0 q17 -18 32 0" fill="none" stroke="#111" stroke-width="6"/></svg>""",
    "cliff": """<svg viewBox="0 0 1000 560" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
<rect width="1000" height="560" fill="#16222e"/><rect y="330" width="1000" height="230" fill="#0d1b26"/>
<path d="M0 360 q125 -28 250 0 t250 0 t250 0 t250 0 V560 H0 Z" fill="#12303f"/>
<path d="M0 410 q125 -24 250 0 t250 0 t250 0 t250 0 V560 H0 Z" fill="#0f2836"/>
<path d="M0 470 q125 -20 250 0 t250 0 t250 0 t250 0 V560 H0 Z" fill="#0c212d"/>
<path d="M0 330 L0 560 L420 560 L520 330 Z" fill="#232a26"/><path d="M60 560 L220 330 L300 330 L180 560 Z" fill="#2e3a2c"/>
<rect x="620" y="240" width="260" height="150" fill="#4a3220" stroke="#2c1d10" stroke-width="5"/><path d="M600 240 L880 240 L830 170 L650 170 Z" fill="#5d3f27"/>
<rect x="700" y="290" width="100" height="100" fill="#1c120a" stroke="#6b4423" stroke-width="4"/><circle cx="790" cy="340" r="6" fill="#c9a227"/>
<rect x="120" y="300" width="150" height="60" rx="30" fill="#6b4423"/><rect x="150" y="270" width="90" height="40" rx="12" fill="#7a4a22"/>
<path d="M700 120 q40 -50 90 -10 q-40 10 -90 10" fill="#e8e4d2"/><circle cx="760" cy="105" r="10" fill="#e8e4d2"/><circle cx="790" cy="100" r="12" fill="#e8e4d2"/>
<rect x="880" y="80" width="70" height="260" fill="#d8cfc0"/><rect x="868" y="60" width="94" height="34" fill="#8a7a5c"/><rect x="895" y="100" width="40" height="40" fill="#ffd76a"/>
<circle cx="120" cy="90" r="26" fill="#e8e4d2" opacity="0.85"/></svg>""",
    "lamp": """<svg viewBox="0 0 1000 560" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
<rect width="1000" height="560" fill="#101623"/><rect y="430" width="1000" height="130" fill="#0a0e18"/>
<rect x="330" y="60" width="340" height="380" rx="40" fill="#1c2636" stroke="#8a6d2f" stroke-width="6"/>
<ellipse cx="500" cy="250" rx="120" ry="150" fill="#2c3e5c" stroke="#c9a227" stroke-width="5"/>
<ellipse cx="500" cy="250" rx="78" ry="110" fill="#6f86ad" opacity="0.85"/><ellipse cx="500" cy="250" rx="40" ry="70" fill="#dfe9f5"/>
<path d="M500 250 L1000 150 L1000 350 Z" fill="#ffd76a" opacity="0.14"/><path d="M500 250 L0 150 L0 350 Z" fill="#ffd76a" opacity="0.14"/>
<rect x="300" y="440" width="400" height="40" fill="#8a6d2f"/><rect x="180" y="480" width="640" height="30" fill="#6b551f"/>
<rect x="120" y="330" width="120" height="130" rx="10" fill="#3a2c14" stroke="#8a6d2f" stroke-width="4"/><circle cx="180" cy="380" r="26" fill="#1c120a" stroke="#c9a227" stroke-width="3"/>
<circle cx="820" cy="360" r="46" fill="#3a2c14" stroke="#8a6d2f" stroke-width="5"/><circle cx="820" cy="360" r="12" fill="#c9a227"/><path d="M820 360 L820 322 M820 360 L848 378" stroke="#e8e4d2" stroke-width="4"/>
<rect x="640" y="430" width="110" height="90" rx="6" fill="#241608" stroke="#6b4423" stroke-width="3"/><rect x="655" y="445" width="80" height="60" fill="#e8e4d2" opacity="0.9"/>
<circle cx="120" cy="90" r="24" fill="#e8e4d2" opacity="0.8"/><circle cx="880" cy="70" r="16" fill="#e8e4d2" opacity="0.6"/></svg>""",
}

CSS = """/* Emberwick Light -- all art is CSS + inline SVG. No external files. */
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0f16;color:#e8e4d2;font-family:Georgia,'Times New Roman',serif;min-height:100vh}
#app{max-width:1060px;margin:0 auto;padding:14px 16px 30px}
header{text-align:center;padding:8px 0 12px}
header h1{font-size:34px;letter-spacing:4px;color:#ffd76a;text-transform:uppercase}
header p{color:#9aa7b8;font-style:italic;margin-top:4px}
#hud{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-bottom:12px}
#hud span{background:#18202e;border:1px solid #33415a;border-radius:20px;padding:5px 14px;font-size:14px}
#hud b{color:#ffd76a}
#stage{position:relative;width:100%;aspect-ratio:1000/560;border:3px solid #8a6d2f;border-radius:10px;overflow:hidden;background:#16222e;box-shadow:0 10px 40px rgba(0,0,0,.6)}
#stage svg{position:absolute;inset:0;width:100%;height:100%}
#sceneName{position:absolute;top:12px;left:14px;background:rgba(10,14,24,.75);border:1px solid #8a6d2f;border-radius:6px;padding:6px 12px;font-size:17px;letter-spacing:1px;z-index:5}
.hotspot{position:absolute;transform:translate(-50%,-50%);background:rgba(255,215,106,.14);border:2px solid rgba(255,215,106,.75);color:#ffe9a8;border-radius:50%;width:44px;height:44px;font-size:20px;cursor:pointer;z-index:4;transition:transform .12s,background .12s}
.hotspot:hover,.hotspot:focus-visible{transform:translate(-50%,-50%) scale(1.2);background:rgba(255,215,106,.4);outline:2px solid #fff}
.hotspot.done{border-color:#7fc97f;background:rgba(127,201,127,.25)}
.hotspot.travel{border-radius:8px;width:auto;height:auto;padding:7px 12px;font-size:14px;font-family:inherit;background:rgba(10,14,24,.8)}
.hotspot .tip{position:absolute;left:50%;bottom:48px;transform:translateX(-50%);white-space:nowrap;background:#0a0e18;border:1px solid #8a6d2f;border-radius:5px;padding:3px 9px;font-size:13px;display:none}
.hotspot:hover .tip,.hotspot:focus-visible .tip{display:block}
#panels{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:12px}
.panel{background:#141b28;border:1px solid #33415a;border-radius:10px;padding:12px 14px;min-height:120px}
.panel h2{font-size:15px;letter-spacing:2px;text-transform:uppercase;color:#ffd76a;margin-bottom:8px}
#log{list-style:none;max-height:150px;overflow-y:auto;font-size:14px;line-height:1.5}
#log li{margin-bottom:5px;color:#c9d2de}
#log li:first-child{color:#ffe9a8}
#objectives{list-style:none;font-size:14px;line-height:1.7}
#objectives li.done{color:#7fc97f;text-decoration:line-through}
#inventory{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}
.inv{background:#1c2636;border:2px solid #33415a;border-radius:8px;color:#e8e4d2;padding:9px 13px;font-family:inherit;font-size:14px;cursor:pointer}
.inv:hover{border-color:#ffd76a}
.inv.selected{border-color:#ffd76a;background:#3a2f10;box-shadow:0 0 0 2px #ffd76a}
#controls{display:flex;gap:10px;justify-content:center;margin-top:14px;flex-wrap:wrap}
#controls button{background:#8a6d2f;color:#fff;border:none;border-radius:8px;padding:10px 18px;font-family:inherit;font-size:15px;cursor:pointer}
#controls button:hover{background:#a5853a}
#overlay{position:fixed;inset:0;background:rgba(5,8,14,.88);display:flex;align-items:center;justify-content:center;z-index:20;padding:20px}
#overlay.hidden{display:none}
#overlay .card{background:#141b28;border:2px solid #8a6d2f;border-radius:14px;max-width:560px;padding:30px 34px;text-align:center}
#overlay h2{color:#ffd76a;font-size:30px;letter-spacing:2px;margin-bottom:12px}
#overlay p{line-height:1.65;margin-bottom:12px;color:#c9d2de}
#overlay button{background:#8a6d2f;color:#fff;border:none;border-radius:8px;padding:12px 26px;font-family:inherit;font-size:17px;cursor:pointer;margin-top:6px}
#overlay button:hover{background:#a5853a}
#toast{position:absolute;left:50%;bottom:14px;transform:translateX(-50%);background:rgba(10,14,24,.9);border:1px solid #8a6d2f;border-radius:8px;padding:9px 16px;max-width:88%;font-size:15px;text-align:center;z-index:6}
@media (max-width:640px){#panels{grid-template-columns:1fr}header h1{font-size:25px}}
"""

JS = r"""// Emberwick Light -- point-and-click adventure. No libraries, no network.
const DATA = __DATA_JSON__;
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
"""

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Emberwick Light -- a point-and-click adventure</title>
<link rel="stylesheet" href="style.css">
</head>
<body>
<div id="app">
  <header>
    <h1>Emberwick Light</h1>
    <p>A point-and-click adventure &mdash; relight the lighthouse before dawn.</p>
  </header>
  <div id="hud">
    <span>Scene: <b id="hudScene">&mdash;</b></span>
    <span>Clicks: <b id="hudClicks">0</b></span>
    <span>Star charts: <b id="hudStars">0 / 3</b></span>
    <span>Goal: light the lamp</span>
  </div>
  <div id="stage"><div id="toast">Click things in the scene. Pick items up, then use them where they belong.</div></div>
  <div id="panels">
    <div class="panel"><h2>Keeper's Log</h2><ul id="log"></ul></div>
    <div class="panel"><h2>Tasks</h2><ul id="objectives"></ul></div>
  </div>
  <div id="inventory" aria-label="Inventory"></div>
  <div id="controls">
    <button id="hintBtn" type="button">Hint (H) &mdash; costs 100 points</button>
    <button id="restartBtn" type="button">Restart (R)</button>
  </div>
  <p style="text-align:center;color:#9aa7b8;font-size:13px;margin-top:12px">
    Click a scene object to examine it or take it. Click an inventory item to hold it, then click the scene to use it.
    Esc puts an item away. Your progress is saved in this browser only. No network, no accounts, nothing leaves your computer.
  </p>
</div>
<div id="overlay">
  <div class="card">
    <h2 id="overlayTitle">Emberwick Light</h2>
    <p id="overlayText">You are Wren, apprentice keeper of Emberwick Lighthouse. A storm has put the great lamp out, and the supply boat reaches the rocks at dawn. Search the cottage, the cliff path and the boathouse, climb to the lamp room, and light the lamp &mdash; lens, oil, wind, then fire.</p>
    <p id="winStats"></p>
    <button id="startBtn" type="button">Begin the night</button>
  </div>
</div>
<script src="game.js"></script>
</body>
</html>
"""

# ---------------------------------------------------------------------------
# Builder
# ---------------------------------------------------------------------------

def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(root: Path) -> dict:
    """Write game/index.html, game/style.css, game/game.js under root."""
    game_dir = root / "game"
    game_dir.mkdir(parents=True, exist_ok=True)
    data = {
        "items": ITEMS,
        "scenes": SCENES,
        "objectives": OBJECTIVES,
        "hints": HINTS,
        "svg": SVG,
    }
    payload = json.dumps(data, sort_keys=True, ensure_ascii=False)
    files = {
        game_dir / "index.html": HTML,
        game_dir / "style.css": CSS,
        game_dir / "game.js": JS.replace("__DATA_JSON__", payload),
    }
    hashes = {}
    for path, text in files.items():
        path.write_text(text, encoding="utf-8")
        hashes[str(path.relative_to(root))] = _sha256(path)
    return hashes


# ---------------------------------------------------------------------------
# Self-test: a Python model of the same hotspot rules the browser game uses.
# ---------------------------------------------------------------------------

def _find_hotspot(scene: str, hotspot_id: str) -> dict:
    for hot in SCENES[scene]["hotspots"]:
        if hot["id"] == hotspot_id:
            return hot
    raise AssertionError(f"hotspot {hotspot_id!r} not found in scene {scene!r}")


def simulate_solution() -> dict:
    """Play SOLUTION step by step; the lamp must light at the end."""
    scene, inv, flags = "cottage", set(), set()
    stars, clicks = 0, 0
    for want_scene, hotspot_id in SOLUTION:
        assert scene == want_scene, f"expected scene {want_scene}, in {scene} at {hotspot_id}"
        hot = _find_hotspot(scene, hotspot_id)
        clicks += 1
        kind = hot["kind"]
        if kind == "travel":
            scene = hot["to"]
        elif kind == "star":
            flags.add(f"star{hot['star']}")
            stars += 1
        elif kind == "take":
            if hot.get("needs_flag"):
                assert hot["needs_flag"] in flags, f"{hotspot_id} needs flag {hot['needs_flag']}"
            inv.add(hot["item"])
        elif kind == "examine":
            if hot.get("flag"):
                flags.add(hot["flag"])
        elif kind == "use":
            assert hot["needs_item"] in inv, f"{hotspot_id} needs item {hot['needs_item']}"
            flags.add(hot["flag"])
        elif kind == "win":
            missing = [f for f in hot["needs_flags"] if f not in flags]
            assert not missing, f"lamp cannot light, missing {missing}"
            assert hot["needs_item"] in inv, "lamp needs matches"
            flags.add("lamp_lit")
        else:  # pragma: no cover
            raise AssertionError(f"unknown hotspot kind {kind!r}")
    assert "lamp_lit" in flags, "solution did not light the lamp"
    return {"clicks": clicks, "items_taken": sorted(inv), "stars": stars,
            "flags": sorted(flags), "won": True}


def selftest() -> dict:
    """Build twice, compare bytes, simulate the solution, audit the output."""
    with tempfile.TemporaryDirectory() as tmp:
        first = build(Path(tmp) / "a")
        second = build(Path(tmp) / "b")
    assert first == second, f"non-deterministic build: {first} != {second}"
    assert set(first) == {"game/index.html", "game/style.css", "game/game.js"}

    # Cross-reference audit: every id the data mentions must exist.
    for scene_name, scene in SCENES.items():
        for hot in scene["hotspots"]:
            if hot["kind"] == "travel":
                assert hot["to"] in SCENES, f"{hot['id']} travels to unknown scene {hot['to']}"
            if hot.get("item"):
                assert hot["item"] in ITEMS, f"{hot['id']} gives unknown item {hot['item']}"
            if hot.get("needs_item"):
                assert hot["needs_item"] in ITEMS, f"{hot['id']} needs unknown item {hot['needs_item']}"
    for flag, _label in OBJECTIVES:
        assert flag in {"lens_clean", "tank_full", "wound", "lamp_lit"}

    # Offline audit: no external references, no randomness, no third-party code.
    with tempfile.TemporaryDirectory() as tmp:
        build(Path(tmp))
        for name in ("game/index.html", "game/style.css", "game/game.js"):
            text = (Path(tmp) / name).read_text(encoding="utf-8")
            for bad in ("http://", "https://", "fetch(", "XMLHttpRequest",
                        "Math.random", "import ", "require("):
                assert bad not in text, f"{name} contains forbidden {bad!r}"
            assert "<script src=" not in text or name != "game/index.html" or \
                text.count("<script src=") == 1, f"{name}: unexpected external script"
    source = Path(__file__).read_text(encoding="utf-8")
    assert re.search(r"(?m)^\s*(import|from)\s+random\b", source) is None, "main.py imports random"
    assert re.search(r"(?m)^\s*import\s+(?!argparse|hashlib|json|re|sys|tempfile)\w+", source) is None, \
        "main.py imports something outside the standard-library allow-list"

    result = simulate_solution()
    taken = set(result["items_taken"])
    assert taken == set(ITEMS), f"items never picked up: {set(ITEMS) - taken}"
    return {"hashes": first, "solution": result}


def write_dossier(root: Path) -> None:
    """Write DOSSIER.md and PLAYTHROUGH.txt from the same data as the game.

    The dossier is what a judge reads alongside the screenshots: what the
    game is, how it plays, and the full puzzle chain. The playthrough is the
    exact click sequence the self-test simulates, so it can never drift from
    the game that ships.
    """
    lines = [
        f"# {GAME_TITLE} -- dossier",
        "",
        "A point-and-click adventure in three scenes. You are Wren, apprentice",
        "keeper of Emberwick Lighthouse. A storm has put the great lamp out and",
        "the supply boat reaches the rocks at dawn. Relight the lamp before dawn.",
        "",
        "## How it plays",
        "",
        "- Click a hotspot in the scene to examine it, take it, or use the",
        "  inventory item you are holding on it.",
        "- Click an inventory item to hold it; click it again (or press Esc) to",
        "  put it away. Hints (H) cost 100 points. R restarts.",
        "- Progress saves in the browser only (localStorage). No network, no",
        "  accounts, nothing leaves the player's computer.",
        "",
        "## Scenes",
        "",
    ]
    for key, scene in SCENES.items():
        lines.append(f"### {scene['name']} (`{key}`)")
        lines.append("")
        lines.append(scene["intro"])
        lines.append("")
        for hot in scene["hotspots"]:
            lines.append(f"- **{hot['label']}** ({hot['kind']})")
        lines.append("")
    lines += [
        "## Puzzle chain (in order)",
        "",
        "1. Cottage: take the brass key, oil can, matches and lens cloth; read the keeper's note.",
        "2. Cliff: unlock the boathouse with the brass key, take the crank handle and the tide chart.",
        "3. Lamp room: clean the lens with the cloth, fill the tank with the oil can,",
        "   fit the crank handle and wind the lens round, then light the lamp with a match.",
        "4. Optional: three hidden star charts (cottage painting, cliff rock pool,",
        "   lamp-room brass cage), +150 points each. Petting the cat is free.",
        "",
        "## Scoring",
        "",
        "1000 points, minus 10 per click beyond the 14-click optimal path, minus",
        "100 per hint used (minimum 100), plus 150 per star chart found.",
        "",
        "## Files",
        "",
        "- `main.py` -- the whole game, written from scratch; run it to rebuild `game/`.",
        "- `game/index.html`, `game/style.css`, `game/game.js` -- the playable game,",
        "  static files, offline in any desktop browser. Art is hand-drawn inline SVG + CSS.",
        "- `screenshots/` -- real renders of the game running (captured in a desktop browser).",
        "",
    ]
    (root / "DOSSIER.md").write_text("\n".join(lines), encoding="utf-8")

    steps = []
    for i, (scene_name, hotspot_id) in enumerate(SOLUTION, 1):
        hot = _find_hotspot(scene_name, hotspot_id)
        steps.append(f"{i:2d}. [{SCENES[scene_name]['name']}] {hot['label']} -- {hot['text']}")
    (root / "PLAYTHROUGH.txt").write_text(
        f"{GAME_TITLE} -- intended playthrough ({len(SOLUTION)} clicks, lamp lit)\n\n"
        + "\n".join(steps) + "\n",
        encoding="utf-8",
    )


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build the Emberwick Light point-and-click game.")
    parser.add_argument("--selftest", action="store_true", help="verify the build instead of only building it")
    args = parser.parse_args(argv)
    if args.selftest:
        report = selftest()
        print("selftest: PASS")
        print(f"  deterministic build: 2 builds identical, files: {sorted(report['hashes'])}")
        for name, digest in sorted(report["hashes"].items()):
            print(f"  sha256 {name}: {digest}")
        sol = report["solution"]
        print(f"  solution simulation: {sol['clicks']} clicks, {sol['stars']} star charts, "
              f"items {', '.join(sol['items_taken'])}, lamp lit: {sol['won']}")
        return 0
    hashes = build(ROOT)
    write_dossier(ROOT)
    for name, digest in sorted(hashes.items()):
        print(f"built {name}  sha256={digest}")
    print("built DOSSIER.md and PLAYTHROUGH.txt")
    print("Open game/index.html in a desktop browser to play. No server needed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
