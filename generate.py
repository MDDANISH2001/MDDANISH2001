"""
Generates the animated SVG assets for the GitHub profile README, in the same
cosmic look as the portfolio (colours, gradient text, the corner orbit menu).

    python generate.py        # writes everything into ./assets

All copy lives in the CONTENT section below. Edit it and re-run.
SVGs on GitHub can't load web fonts or scripts, so text uses system font stacks
and every animation is plain CSS inside the SVG (it also respects reduced motion).
"""

import math
import random
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).parent / "assets"
OUT.mkdir(exist_ok=True)

# ───────────────────────────── palette (from the portfolio) ─────────────────────────────
SPACE_950 = "#04050d"
SPACE_900 = "#070a1a"
PANEL = "#0b0e1f"
NOVA_400 = "#60a5fa"
NOVA_500 = "#3b82f6"
NOVA_600 = "#2563eb"
AQUA = "#67e8f9"
NEBULA = "#a78bfa"
FLARE = "#f472b6"
SLATE_200 = "#e2e8f0"
SLATE_300 = "#cbd5e1"
SLATE_400 = "#94a3b8"
SLATE_500 = "#64748b"
EMERALD = "#34d399"

DISPLAY = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', 'Cascadia Code', 'SFMono-Regular', Consolas, 'Liberation Mono', monospace"

# ───────────────────────────── CONTENT ─────────────────────────────
NAME_TOP, NAME_BOTTOM = "MD", "DANISH"
ROTATING = [
    "multi-touch WebGL walls",
    "real-time platforms",
    "live-event installations",
    "production APIs",
    "things people touch",
]
TAGLINE = "Full-stack engineer · React · TypeScript · Node.js · WebGL"
MENU = ["Home", "About", "Journey", "Work", "Skills", "Contact"]

SECTIONS = {
    "about": ("01", "About", [("Engineer by trade, ", False), ("builder", True), (" by obsession.", False)]),
    "stack": ("02", "Toolkit", [("The stack I ", False), ("reach for.", True)]),
    "work": ("03", "Selected work", [("Things I've built that ", False), ("people touch.", True)]),
    "stats": ("04", "In numbers", [("GitHub, ", False), ("in orbit.", True)]),
    "now": ("05", "Right now", [("Currently ", False), ("exploring.", True)]),
    "contact": ("06", "Contact", [("Let's build ", False), ("something.", True)]),
}

ORBIT = {
    "inner": ["React", "TypeScript", "Node.js", "Three.js"],
    "middle": ["WebGL", "Express", "MongoDB", "WebSocket", "Tailwind", "Python"],
    "outer": ["GLSL", "AWS", "libsodium", "OpenCV", "Socket.IO", "C++", "Motion", "D3"],
}
SKILL_GROUPS = [
    ("Frontend", AQUA, ["React", "TypeScript", "Three.js", "WebGL", "GLSL", "Canvas API", "D3-geo", "Tailwind", "Motion", "shadcn/ui"]),
    ("Backend", NOVA_400, ["Node.js", "Express", "REST", "WebSocket", "Socket.IO", "MongoDB"]),
    ("Security & Cloud", NEBULA, ["JWT", "OAuth", "libsodium", "Rate limiting", "OWASP", "AWS EC2", "AWS S3", "CI/CD", "Linux"]),
    ("Languages & AI", FLARE, ["JavaScript", "TypeScript", "Python", "C++", "OpenCV", "HuggingFace", "LLM agents"]),
]

FEATURED = {
    "file": "card-lidar.svg",
    "kicker": "Featured · Real-time multi-touch WebGL platform",
    "title": "LiDAR Interactive Touch Wall",
    "body": [
        "A spinning laser turns a 4.5-meter projection wall into a giant multi-touch surface.",
        "A Python pipeline turns raw LiDAR echoes into calibrated touches (OpenCV homography),",
        "streams them over WebSocket, and the browser renders million-particle GPU simulations.",
    ],
    "metrics": [("4.5 × 2.4 m", "touch surface"), ("~1.5 ms", "pipeline → browser"), ("10–15 Hz", "laser scan"), ("1M", "GPU particles"), ("60 fps", "render target")],
    "stack": ["Python", "OpenCV", "WebSocket", "React", "TypeScript", "three.js", "GLSL"],
}

CARDS = [
    {
        "file": "card-codex.svg",
        "visual": "cipher",
        "kicker": "Real-time · Security groundwork",
        "status": "E2E in progress",
        "title": "Codex — Real-time Chat",
        "body": [
            "1:1 and group chat over Socket.IO rooms with JWT auth,",
            "bcrypt accounts and per-user / per-group libsodium keys —",
            "the foundation for end-to-end encryption, next milestone.",
        ],
        "stack": ["React", "Socket.IO", "Express", "MongoDB", "libsodium"],
    },
    {
        "file": "card-devpalace.svg",
        "visual": "graph",
        "kicker": "Developer marketplace",
        "status": "In development",
        "title": "Dev Palace",
        "body": [
            "Clients post projects through a six-step wizard and get",
            "matched in real time with developers whose skills fit —",
            "MongoDB matching, live Socket.IO alerts, role-based auth.",
        ],
        "stack": ["React 19", "Express 5", "MongoDB", "Socket.IO", "Zod"],
    },
    {
        "file": "card-threejs.svg",
        "visual": "atom",
        "kicker": "WebGL experiments",
        "status": None,
        "title": "Three.js Lab — 3D Periodic Table",
        "body": [
            "Click a tile and the camera flies to a live atom of that",
            "element: nucleons on a golden-angle sphere, electrons on",
            "tilted shells. Raw three.js, ~7,900 meshes on screen.",
        ],
        "stack": ["three.js", "TypeScript", "React", "WebGL"],
    },
    {
        "file": "card-linows.svg",
        "visual": "kernel",
        "kicker": "Security-first desktop OS",
        "status": "Architecture phase",
        "title": "Linows",
        "body": [
            "An x86_64 desktop OS designed architecture-first: a hardened",
            "Linux track plus a microkernel research track, a threat model",
            "and 7 ADRs — with SBOMs and licence scanning already in CI.",
        ],
        "stack": ["Systems design", "x86_64", "Linux", "Rust", "seL4"],
    },
]

NOW = [
    ("AI agents & LLM tooling", "Autonomous workflows that actually ship", AQUA),
    ("Security engineering", "Threat models, OWASP, API hardening", NEBULA),
    ("Linows", "Designing a security-first desktop OS", FLARE),
]

# ───────────────────────────── helpers ─────────────────────────────

REDUCED = "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }"


def svg(w, h, body, style="", title=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{escape(title)}">\n'
        f"<title>{escape(title)}</title>\n"
        f"<style>\n{style}\n{REDUCED}\n</style>\n{body}\n</svg>\n"
    )


def cosmic_gradient(gid, x1="0%", x2="100%"):
    return (
        f'<linearGradient id="{gid}" x1="{x1}" y1="0" x2="{x2}" y2="0">'
        f'<stop offset="0" stop-color="{AQUA}"/><stop offset=".3" stop-color="{NOVA_400}"/>'
        f'<stop offset=".6" stop-color="{NEBULA}"/><stop offset="1" stop-color="{FLARE}"/></linearGradient>'
    )


def stars(w, h, n, seed, max_r=1.6):
    rnd = random.Random(seed)
    tints = ["#ffffff", "#bae6fd", "#c7d2fe", "#e9d5ff", "#a5f3fc"]
    out = []
    for i in range(n):
        z = rnd.random() ** 2 * 0.9 + 0.1
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        dur = rnd.uniform(2.2, 5.5)
        delay = -rnd.uniform(0, 5)
        out.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{z * max_r + 0.25:.2f}" fill="{rnd.choice(tints)}" '
            f'opacity="{0.25 + z * 0.7:.2f}" class="tw" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        )
    return "\n".join(out)


STAR_CSS = """
.tw { animation: tw 4s ease-in-out infinite; }
@keyframes tw { 0%,100% { opacity: .9 } 50% { opacity: .2 } }
"""


def text_width(s, size, mono=False):
    """rough width estimate used for laying out chips"""
    k = 0.61 if mono else 0.56
    return len(s) * size * k


def chip(x, y, label, size=12, fill="rgba(255,255,255,0.05)", stroke="rgba(255,255,255,0.12)", color=SLATE_300, mono=True, pad=10, h=24):
    w = text_width(label, size, mono) + pad * 2
    family = MONO if mono else DISPLAY
    return (
        f'<g transform="translate({x:.1f},{y:.1f})"><rect width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{fill}" stroke="{stroke}"/>'
        f'<text x="{w / 2:.1f}" y="{h / 2 + size * 0.36:.1f}" text-anchor="middle" font-family="{family}" font-size="{size}" fill="{color}">{escape(label)}</text></g>'
    ), w


def chips_row(x, y, labels, gap=8, max_x=None, **kw):
    out, cx, cy = [], x, y
    for lab in labels:
        c, w = chip(cx, cy, lab, **kw)
        if max_x and cx + w > max_x and cx > x:
            cx, cy = x, cy + (kw.get("h", 24) + 8)
            c, w = chip(cx, cy, lab, **kw)
        out.append(c)
        cx += w + gap
    return "\n".join(out), cy


def write(name, content):
    (OUT / name).write_text(content, encoding="utf-8")
    print("wrote", name)


# ───────────────────────────── header ─────────────────────────────

def header():
    W, H = 1200, 420
    R = 300  # the corner planet
    r = R * 0.7
    style = STAR_CSS + f"""
.drift1 {{ animation: drift1 26s ease-in-out infinite; }}
.drift2 {{ animation: drift2 32s ease-in-out infinite; }}
@keyframes drift1 {{ 50% {{ transform: translate(60px, 30px); }} }}
@keyframes drift2 {{ 50% {{ transform: translate(-50px, -20px); }} }}

.planet {{ transform-box: view-box; transform-origin: 1200px 0px; animation: grow 1.4s cubic-bezier(.34,1.56,.64,1) both; }}
@keyframes grow {{ from {{ transform: scale(0); }} to {{ transform: scale(1); }} }}
.spin {{ transform-box: view-box; transform-origin: 1200px 0px; animation: spin 26s linear infinite; }}
@keyframes spin {{ to {{ transform: rotate(360deg); }} }}
.radar {{ transform-box: view-box; transform-origin: 1200px 0px; animation: spin 7s linear infinite; }}

.item {{ opacity: 0; animation: item .6s ease-out forwards; }}
@keyframes item {{ from {{ opacity: 0; transform: translateX(24px); }} to {{ opacity: 1; transform: none; }} }}
.ping {{ transform-box: fill-box; transform-origin: center; animation: ping 1.8s ease-out infinite; }}
@keyframes ping {{ from {{ transform: scale(1); opacity: .8; }} to {{ transform: scale(3); opacity: 0; }} }}

.rise {{ opacity: 0; animation: rise .9s cubic-bezier(.22,1,.36,1) forwards; }}
@keyframes rise {{ from {{ opacity: 0; transform: translateY(26px); }} to {{ opacity: 1; transform: none; }} }}

.word {{ opacity: 0; animation: word {len(ROTATING) * 3}s infinite; }}
@keyframes word {{
  0% {{ opacity: 0; transform: translateY(14px); }}
  {100 / len(ROTATING) * 0.18:.1f}% {{ opacity: 1; transform: none; }}
  {100 / len(ROTATING) * 0.85:.1f}% {{ opacity: 1; transform: none; }}
  {100 / len(ROTATING):.1f}% {{ opacity: 0; transform: translateY(-14px); }}
  100% {{ opacity: 0; }}
}}
.caret {{ animation: blink 1s steps(1) infinite; }}
@keyframes blink {{ 50% {{ opacity: 0; }} }}

.meteor {{ animation: meteor 9s ease-in infinite 2.5s; opacity: 0; }}
@keyframes meteor {{
  0% {{ opacity: 0; transform: translate(0, 0); }}
  3% {{ opacity: 1; }}
  14% {{ opacity: 0; transform: translate(-420px, 210px); }}
  100% {{ opacity: 0; transform: translate(-420px, 210px); }}
}}
"""
    defs = f"""
<defs>
  {cosmic_gradient("cosmic")}
  <radialGradient id="planet" cx="1200" cy="0" r="{R}" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="{NOVA_600}" stop-opacity=".95"/>
    <stop offset=".38" stop-color="#1e3aaf" stop-opacity=".9"/>
    <stop offset=".7" stop-color="#311e81" stop-opacity=".88"/>
    <stop offset="1" stop-color="#0c1130" stop-opacity=".95"/>
  </radialGradient>
  <radialGradient id="neb1"><stop offset="0" stop-color="{NOVA_600}" stop-opacity=".35"/><stop offset="1" stop-color="{NOVA_600}" stop-opacity="0"/></radialGradient>
  <radialGradient id="neb2"><stop offset="0" stop-color="#8b5cf6" stop-opacity=".28"/><stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></radialGradient>
  <radialGradient id="neb3"><stop offset="0" stop-color="{FLARE}" stop-opacity=".14"/><stop offset="1" stop-color="{FLARE}" stop-opacity="0"/></radialGradient>
  <radialGradient id="vignette" cx=".5" cy=".5" r=".75"><stop offset=".55" stop-color="{SPACE_950}" stop-opacity="0"/><stop offset="1" stop-color="{SPACE_950}" stop-opacity=".85"/></radialGradient>
  <linearGradient id="arm" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{AQUA}" stop-opacity=".9"/><stop offset="1" stop-color="{AQUA}" stop-opacity="0"/></linearGradient>
  <linearGradient id="meteor" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#cffafe"/><stop offset="1" stop-color="#cffafe" stop-opacity="0"/></linearGradient>
  <clipPath id="frame"><rect width="{W}" height="{H}" rx="24"/></clipPath>
  <clipPath id="planetClip"><circle cx="1200" cy="0" r="{R}"/></clipPath>
</defs>"""

    # menu items stepped along the arc, like the portfolio's orbit nav
    items = []
    n = len(MENU)
    for i, label in enumerate(MENU):
        t = i / (n - 1)
        y = r * (0.22 + 0.7 * t)
        x = math.sqrt(r * r - y * y)
        dx, dy = 1200 - x, y
        active = i == 0
        fill = "url(#cosmic)" if active else "rgba(255,255,255,0.82)"
        ping = f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="5" fill="{AQUA}" class="ping"/>' if active else ""
        dot_fill = AQUA if active else SPACE_900
        dot_stroke = AQUA if active else "rgba(255,255,255,0.6)"
        items.append(
            f'<g class="item" style="animation-delay:{1.0 + i * 0.08:.2f}s">{ping}'
            f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="5" fill="{dot_fill}" stroke="{dot_stroke}" stroke-width="1.5"/>'
            f'<text x="{dx - 16:.1f}" y="{dy + 6:.1f}" text-anchor="end" font-family="{DISPLAY}" font-weight="700" font-size="18" fill="{fill}">{label}</text>'
            f'<text x="{dx - 24 - text_width(label, 18) * 1.12:.1f}" y="{dy + 5:.1f}" text-anchor="end" font-family="{MONO}" font-size="10" fill="{AQUA}" fill-opacity=".7">{i + 1:02d}</text></g>'
        )

    words = "\n".join(
        f'<text x="106" y="0" class="word" style="animation-delay:{i * 3}s" font-family="{DISPLAY}" font-weight="700" font-size="28" fill="{AQUA}">{escape(w)}</text>'
        for i, w in enumerate(ROTATING)
    )

    body = f"""{defs}
<g clip-path="url(#frame)">
  <rect width="{W}" height="{H}" fill="{SPACE_950}"/>
  <circle cx="160" cy="40" r="360" fill="url(#neb1)" class="drift1"/>
  <circle cx="820" cy="380" r="340" fill="url(#neb2)" class="drift2"/>
  <circle cx="480" cy="460" r="300" fill="url(#neb3)" class="drift1"/>
  {stars(W, H, 110, 7)}
  <g class="meteor"><line x1="1010" y1="40" x2="1130" y2="-20" stroke="url(#meteor)" stroke-width="1.6" stroke-linecap="round"/></g>

  <!-- the corner orbit: the portfolio's navigation, as a planet -->
  <g class="planet">
    <circle cx="1200" cy="0" r="{R}" fill="url(#planet)" stroke="rgba(255,255,255,0.12)"/>
    <circle cx="1200" cy="0" r="{R * 0.92:.0f}" fill="none" stroke="rgba(255,255,255,0.1)" stroke-dasharray="4 6"/>
    <circle cx="1200" cy="0" r="{r:.0f}" fill="none" stroke="rgba(255,255,255,0.25)"/>
    <circle cx="1200" cy="0" r="{R * 0.3:.0f}" fill="none" stroke="rgba(255,255,255,0.1)" stroke-dasharray="4 6"/>
    <g clip-path="url(#planetClip)">
      <g class="radar"><line x1="1200" y1="0" x2="{1200 - R}" y2="0" stroke="url(#arm)" stroke-width="2"/></g>
    </g>
    <g class="spin"><circle cx="{1200 - r:.0f}" cy="0" r="4" fill="{AQUA}"/><circle cx="{1200 - r:.0f}" cy="0" r="10" fill="{AQUA}" opacity=".25"/></g>
  </g>
  {''.join(items)}

  <!-- left: status pill, name, rotating line -->
  <g class="rise" style="animation-delay:.1s">
    <rect x="60" y="54" width="282" height="34" rx="17" fill="rgba(255,255,255,0.04)" stroke="rgba(255,255,255,0.1)"/>
    <circle cx="82" cy="71" r="4" fill="{EMERALD}"/><circle cx="82" cy="71" r="4" fill="{EMERALD}" class="ping"/>
    <text x="96" y="76" font-family="{MONO}" font-size="13" fill="{SLATE_300}">Open to remote roles worldwide</text>
  </g>
  <text x="54" y="182" class="rise" style="animation-delay:.2s" font-family="{DISPLAY}" font-weight="900" font-size="108" letter-spacing="-4" fill="#ffffff">{NAME_TOP}</text>
  <text x="54" y="282" class="rise" style="animation-delay:.32s" font-family="{DISPLAY}" font-weight="900" font-size="108" letter-spacing="-4" fill="url(#cosmic)">{NAME_BOTTOM}</text>
  <g transform="translate(60,334)"><g class="rise" style="animation-delay:.6s">
    <text x="0" y="0" font-family="{DISPLAY}" font-weight="600" font-size="28" fill="{SLATE_400}">I build</text>
    {words}
  </g></g>
  <text x="60" y="378" class="rise" style="animation-delay:.8s" font-family="{MONO}" font-size="14" fill="{SLATE_500}">{escape(TAGLINE)}</text>

  <rect width="{W}" height="{H}" fill="url(#vignette)" pointer-events="none"/>
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="24" fill="none" stroke="rgba(255,255,255,0.08)"/>"""
    write("header.svg", svg(W, H, body, style, "MD Danish — full-stack engineer building real-time, interactive systems"))


# ───────────────────────────── section headings ─────────────────────────────

def section(key):
    idx, eyebrow, parts = SECTIONS[key]
    W, H = 1200, 112
    style = """
.line { transform-box: fill-box; transform-origin: left center; animation: draw 1s cubic-bezier(.22,1,.36,1) .2s both; }
@keyframes draw { from { transform: scaleX(0); } to { transform: scaleX(1); } }
.rise { opacity: 0; animation: rise .9s cubic-bezier(.22,1,.36,1) forwards; }
@keyframes rise { from { opacity: 0; transform: translateY(18px); } to { opacity: 1; transform: none; } }
.glint { animation: glint 4s ease-in-out infinite; }
@keyframes glint { 0%,100% { opacity: .35; } 50% { opacity: 1; } }
"""
    spans = "".join(
        f'<tspan fill="{"url(#cosmic)" if hl else "#ffffff"}">{escape(t)}</tspan>' for t, hl in parts
    )
    full = "".join(t for t, _ in parts)
    body = f"""<defs>{cosmic_gradient("cosmic")}
<linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="{AQUA}"/><stop offset="1" stop-color="{AQUA}" stop-opacity="0"/></linearGradient></defs>
<g class="rise">
  <text x="4" y="26" font-family="{MONO}" font-size="14" letter-spacing="3" fill="{SLATE_500}">{idx}</text>
  <rect class="line" x="34" y="20" width="48" height="1.5" fill="url(#ln)"/>
  <text x="94" y="26" font-family="{MONO}" font-size="14" letter-spacing="3.5" fill="{AQUA}">{escape(eyebrow.upper())}</text>
</g>
<text x="0" y="88" class="rise" style="animation-delay:.12s" font-family="{DISPLAY}" font-weight="700" font-size="46" letter-spacing="-1" >{spans}</text>
<path class="glint" d="M1180 22 l3 8 8 3 -8 3 -3 8 -3 -8 -8 -3 8 -3z" fill="{AQUA}"/>"""
    write(f"section-{key}.svg", svg(W, H, body, style, f"{idx} {eyebrow} — {full}"))


# ───────────────────────────── divider ─────────────────────────────

def divider():
    W, H = 1200, 30
    style = """
.glide { animation: glide 6s ease-in-out infinite; }
@keyframes glide { 0% { transform: translateX(-220px); } 100% { transform: translateX(1200px); } }
.pulse { transform-box: fill-box; transform-origin: center; animation: pulse 3s ease-in-out infinite; }
@keyframes pulse { 50% { transform: scale(1.5) rotate(45deg); opacity: .6; } }
"""
    body = f"""<defs>
<linearGradient id="base" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".14"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="glow" x1="0" x2="1"><stop offset="0" stop-color="{AQUA}" stop-opacity="0"/><stop offset=".5" stop-color="{AQUA}"/><stop offset="1" stop-color="{NEBULA}" stop-opacity="0"/></linearGradient>
<clipPath id="c"><rect width="{W}" height="{H}"/></clipPath></defs>
<g clip-path="url(#c)">
<rect x="0" y="14.5" width="{W}" height="1" fill="url(#base)"/>
<rect class="glide" x="0" y="14" width="220" height="2" rx="1" fill="url(#glow)"/>
</g>
<path class="pulse" d="M600 7 l2.2 5.8 5.8 2.2 -5.8 2.2 -2.2 5.8 -2.2 -5.8 -5.8 -2.2 5.8 -2.2z" fill="{AQUA}"/>"""
    write("divider.svg", svg(W, H, body, style, "divider"))


# ───────────────────────────── skill orbit ─────────────────────────────

def stack():
    W, H = 1200, 560
    CX, CY = 600, 280
    rings = [("inner", 108, 40), ("middle", 172, 60), ("outer", 236, 90)]
    style = STAR_CSS + """
.ring { transform-box: view-box; transform-origin: 600px 280px; animation: spin linear infinite; }
.ring.rev { animation-direction: reverse; }
.counter { transform-box: fill-box; transform-origin: center; animation: spin linear infinite reverse; }
.ring.rev .counter { animation-direction: normal; }
@keyframes spin { to { transform: rotate(360deg); } }
.core { transform-box: fill-box; transform-origin: center; animation: breathe 5s ease-in-out infinite; }
@keyframes breathe { 50% { transform: scale(1.06); } }
.rise { opacity: 0; animation: rise .9s cubic-bezier(.22,1,.36,1) forwards; }
@keyframes rise { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: none; } }
"""
    parts = []
    for k, (key, rad, dur) in enumerate(rings):
        labels = ORBIT[key]
        rev = " rev" if k == 1 else ""
        dash = "" if k == 1 else ' stroke-dasharray="4 7"'
        parts.append(f'<circle cx="{CX}" cy="{CY}" r="{rad}" fill="none" stroke="rgba(255,255,255,{0.22 if k == 1 else 0.1})"{dash}/>')
        g = [f'<g class="ring{rev}" style="animation-duration:{dur}s">']
        for i, lab in enumerate(labels):
            a = 2 * math.pi * i / len(labels) + k * 0.4
            x, y = CX + math.cos(a) * rad, CY + math.sin(a) * rad
            w = text_width(lab, 12, True) + 20
            accent = AQUA if key == "inner" else (NEBULA if key == "middle" else SLATE_300)
            g.append(
                f'<g transform="translate({x:.1f},{y:.1f})"><g class="counter" style="animation-duration:{dur}s">'
                f'<rect x="{-w / 2:.1f}" y="-13" width="{w:.1f}" height="26" rx="13" fill="{SPACE_900}" stroke="rgba(255,255,255,0.14)"/>'
                f'<text y="4.5" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{accent}">{escape(lab)}</text></g></g>'
            )
        g.append("</g>")
        parts.append("".join(g))

    # skill group cards on both sides
    cards = []
    positions = [(24, 40), (24, 300), (906, 40), (906, 300)]
    for (name, color, skills), (x, y) in zip(SKILL_GROUPS, positions):
        row, last_y = chips_row(x + 18, y + 54, skills, max_x=x + 252, size=11, h=22, pad=8, gap=6)
        ch = last_y - y + 22 + 18
        cards.append(
            f'<g class="rise" style="animation-delay:{0.2 + len(cards) * 0.1:.1f}s">'
            f'<rect x="{x}" y="{y}" width="270" height="{max(ch, 150):.0f}" rx="20" fill="rgba(255,255,255,0.03)" stroke="rgba(255,255,255,0.1)"/>'
            f'<circle cx="{x + 24}" cy="{y + 28}" r="5" fill="{color}"/>'
            f'<text x="{x + 38}" y="{y + 33}" font-family="{DISPLAY}" font-weight="700" font-size="16" fill="#fff">{escape(name)}</text>'
            f"{row}</g>"
        )

    body = f"""<defs>
<radialGradient id="core" cx=".35" cy=".3"><stop offset="0" stop-color="{NOVA_500}"/><stop offset=".55" stop-color="#312e81"/><stop offset="1" stop-color="#0c1130"/></radialGradient>
<radialGradient id="halo"><stop offset="0" stop-color="{NOVA_500}" stop-opacity=".35"/><stop offset="1" stop-color="{NOVA_500}" stop-opacity="0"/></radialGradient>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="24"/></clipPath></defs>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="{SPACE_950}"/>
{stars(W, H, 70, 11, 1.3)}
<circle cx="{CX}" cy="{CY}" r="150" fill="url(#halo)"/>
<g class="core"><circle cx="{CX}" cy="{CY}" r="46" fill="url(#core)" stroke="rgba(255,255,255,0.15)"/>
<text x="{CX}" y="{CY + 8}" text-anchor="middle" font-family="{DISPLAY}" font-weight="800" font-size="22" fill="#fff">MD</text></g>
{''.join(parts)}
{''.join(cards)}
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="24" fill="none" stroke="rgba(255,255,255,0.08)"/>"""
    write("stack.svg", svg(W, H, body, style, "Tech stack: React, TypeScript, Node.js, Three.js, WebGL, GLSL, MongoDB, Python and more"))


# ───────────────────────────── project cards ─────────────────────────────

def visual(kind, x, y, w, h):
    """the same motifs the portfolio uses for each project"""
    cx, cy = x + w / 2, y + h / 2
    if kind == "cipher":
        rnd = random.Random(3)
        hexs = "0123456789abcdef"
        rows = []
        for i in range(5):
            ty = y + 26 + i * 20
            if i == 2:
                rows.append(
                    f'<text x="{x + 24}" y="{ty}" font-family="{MONO}" font-size="13" fill="{EMERALD}">'
                    f'<tspan class="dec">socket.emit("message", …)</tspan></text>'
                )
            else:
                a = "".join(rnd.choice(hexs) for _ in range(48))
                b = "".join(rnd.choice(hexs) for _ in range(48))
                rows.append(
                    f'<text x="{x + 24}" y="{ty}" font-family="{MONO}" font-size="13" fill="#334155">'
                    f'<tspan class="flipA">{a}</tspan></text>'
                    f'<text x="{x + 24}" y="{ty}" font-family="{MONO}" font-size="13" fill="#334155">'
                    f'<tspan class="flipB">{b}</tspan></text>'
                )
        return "\n".join(rows)
    if kind == "graph":
        rnd = random.Random(5)
        nodes = [(x + 40 + rnd.random() * (w - 80), y + 22 + rnd.random() * (h - 44)) for _ in range(16)]
        edges = []
        for i, (ax, ay) in enumerate(nodes):
            near = sorted(range(len(nodes)), key=lambda j: (nodes[j][0] - ax) ** 2 + (nodes[j][1] - ay) ** 2)[1:4]
            for j in near:
                if j > i:
                    bx, by = nodes[j]
                    edges.append(
                        f'<line x1="{ax:.0f}" y1="{ay:.0f}" x2="{bx:.0f}" y2="{by:.0f}" stroke="{NOVA_400}" stroke-opacity=".35"/>'
                        f'<line x1="{ax:.0f}" y1="{ay:.0f}" x2="{bx:.0f}" y2="{by:.0f}" stroke="{AQUA}" stroke-width="2" class="pkt" style="animation-delay:{-rnd.random() * 3:.1f}s"/>'
                    )
        dots = "".join(
            f'<circle cx="{nx:.0f}" cy="{ny:.0f}" r="{6 if i == 0 else 4}" fill="{FLARE if i == 0 else NEBULA}" class="{"pulse" if i == 0 else ""}"/>'
            for i, (nx, ny) in enumerate(nodes)
        )
        return "".join(edges) + dots
    if kind == "atom":
        orbits = []
        for i, ang in enumerate([0, 60, 120]):
            orbits.append(
                f'<g transform="rotate({ang} {cx} {cy})"><ellipse cx="{cx}" cy="{cy}" rx="72" ry="22" fill="none" stroke="rgba(255,255,255,0.18)"/>'
                f'<circle r="4.5" fill="{[AQUA, NEBULA, FLARE][i]}"><animateMotion dur="{3 + i}s" repeatCount="indefinite" '
                f'path="M{cx - 72},{cy} a72,22 0 1,0 144,0 a72,22 0 1,0 -144,0"/></circle></g>'
            )
        nucleus = "".join(
            f'<circle cx="{cx + math.cos(i * 2.4) * (i ** 0.5) * 4:.1f}" cy="{cy + math.sin(i * 2.4) * (i ** 0.5) * 4:.1f}" r="5" fill="{NOVA_500 if i % 2 else FLARE}" opacity=".9"/>'
            for i in range(12)
        )
        return "".join(orbits) + f'<g class="pulse">{nucleus}</g>'
    if kind == "kernel":
        layers = ["apps · sandboxed", "services", "platform boundary", "kernel"]
        out = []
        for i, lab in enumerate(layers):
            lw = w - 120 - i * 50
            lx = cx - lw / 2
            ly = y + 18 + i * 27
            out.append(
                f'<rect x="{lx:.0f}" y="{ly}" width="{lw:.0f}" height="21" rx="6" fill="rgba(167,139,250,{0.06 + i * 0.05:.2f})" stroke="rgba(167,139,250,0.35)"/>'
                f'<text x="{cx:.0f}" y="{ly + 15}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{SLATE_300}">{lab}</text>'
            )
        out.append(f'<rect x="{x + 40}" y="{y + 14}" width="{w - 80}" height="2" fill="{AQUA}" opacity=".7" class="scan"/>')
        return "".join(out)
    return ""


CARD_CSS = """
.rise { opacity: 0; animation: rise .9s cubic-bezier(.22,1,.36,1) forwards; }
@keyframes rise { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: none; } }
.flipA { animation: flipA 1.2s steps(1) infinite; }
.flipB { animation: flipB 1.2s steps(1) infinite; }
@keyframes flipA { 50% { opacity: 0; } }
@keyframes flipB { 0% { opacity: 0; } 50% { opacity: 1; } }
.dec { animation: dec 3s ease-in-out infinite; }
@keyframes dec { 0%,100% { opacity: .35; } 40%,70% { opacity: 1; } }
.pkt { stroke-dasharray: 6 200; animation: pkt 3s linear infinite; }
@keyframes pkt { from { stroke-dashoffset: 206; } to { stroke-dashoffset: 0; } }
.pulse { transform-box: fill-box; transform-origin: center; animation: pulse 2.4s ease-in-out infinite; }
@keyframes pulse { 50% { transform: scale(1.18); } }
.scan { animation: scan 3.2s ease-in-out infinite; }
@keyframes scan { 0%,100% { transform: translateY(0); } 50% { transform: translateY(104px); } }
"""


def card(c):
    W, H = 590, 380
    vis_h = 132
    status = ""
    if c["status"]:
        sw = text_width(c["status"], 11, True) + 18
        status = (
            f'<rect x="{W - 24 - sw:.0f}" y="166" width="{sw:.0f}" height="22" rx="11" fill="rgba(253,230,138,0.1)" stroke="rgba(253,230,138,0.3)"/>'
            f'<text x="{W - 24 - sw / 2:.0f}" y="181" text-anchor="middle" font-family="{MONO}" font-size="11" fill="#fde68a">{escape(c["status"])}</text>'
        )
    body_lines = "".join(
        f'<text x="24" y="{252 + i * 22}" font-family="{DISPLAY}" font-size="15" fill="{SLATE_400}">{escape(line)}</text>'
        for i, line in enumerate(c["body"])
    )
    stack_row, _ = chips_row(24, H - 48, c["stack"], size=11, h=24, pad=9, gap=6, fill="rgba(255,255,255,0.05)", stroke="rgba(255,255,255,0.0)", color=SLATE_400)
    body = f"""<defs>
<radialGradient id="vbg" cx=".5" cy="0" r="1"><stop offset="0" stop-color="{NOVA_500}" stop-opacity=".2"/><stop offset=".7" stop-color="{NOVA_500}" stop-opacity="0"/></radialGradient>
<pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="rgba(255,255,255,0.04)"/></pattern>
<clipPath id="vclip"><rect x="20" y="20" width="{W - 40}" height="{vis_h}" rx="16"/></clipPath>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="24"/></clipPath></defs>
<g clip-path="url(#frame)" class="rise">
<rect width="{W}" height="{H}" fill="{PANEL}"/>
<g clip-path="url(#vclip)">
  <rect x="20" y="20" width="{W - 40}" height="{vis_h}" fill="{SPACE_950}"/>
  <rect x="20" y="20" width="{W - 40}" height="{vis_h}" fill="url(#grid)"/>
  <rect x="20" y="20" width="{W - 40}" height="{vis_h}" fill="url(#vbg)"/>
  {visual(c["visual"], 20, 20, W - 40, vis_h)}
</g>
<rect x="20.5" y="20.5" width="{W - 41}" height="{vis_h - 1}" rx="16" fill="none" stroke="rgba(255,255,255,0.08)"/>
<text x="24" y="182" font-family="{MONO}" font-size="11" letter-spacing="2" fill="{AQUA}">{escape(c["kicker"].upper())}</text>
{status}
<text x="24" y="220" font-family="{DISPLAY}" font-weight="700" font-size="25" fill="#fff">{escape(c["title"])}</text>
{body_lines}
{stack_row}
<text x="{W - 24}" y="{H - 31}" text-anchor="end" font-family="{MONO}" font-size="12" fill="{AQUA}">View repo ↗</text>
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="24" fill="none" stroke="rgba(255,255,255,0.1)"/>"""
    write(c["file"], svg(W, H, body, CARD_CSS, f'{c["title"]} — {c["kicker"]}'))


def featured():
    f = FEATURED
    W, H = 1200, 330
    style = STAR_CSS + CARD_CSS + """
.sweep { transform-box: view-box; transform-origin: 1200px 330px; animation: sweep 5s linear infinite; }
@keyframes sweep { from { transform: rotate(-90deg); } to { transform: rotate(0deg); } }
.blip { transform-box: fill-box; transform-origin: center; animation: blip 2.2s ease-out infinite; }
@keyframes blip { from { transform: scale(.6); opacity: .9; } to { transform: scale(2.6); opacity: 0; } }
"""
    body_lines = "".join(
        f'<text x="40" y="{132 + i * 24}" font-family="{DISPLAY}" font-size="16" fill="{SLATE_400}">{escape(l)}</text>'
        for i, l in enumerate(f["body"])
    )
    metrics = []
    mx = 40
    for v, lab in f["metrics"]:
        metrics.append(
            f'<text x="{mx}" y="240" font-family="{DISPLAY}" font-weight="700" font-size="24" fill="#fff">{escape(v)}</text>'
            f'<text x="{mx}" y="260" font-family="{MONO}" font-size="11" fill="{SLATE_500}">{escape(lab)}</text>'
        )
        mx += 150
    stack_row, _ = chips_row(40, 284, f["stack"], size=11, h=24, pad=9, gap=6, color=SLATE_400)
    # touches on the "wall": radar sweep + blips at the right
    rnd = random.Random(9)
    blips = "".join(
        f'<circle cx="{rnd.uniform(930, 1160):.0f}" cy="{rnd.uniform(110, 300):.0f}" r="6" fill="none" stroke="{AQUA}" stroke-width="1.5" class="blip" style="animation-delay:{-rnd.random() * 2:.1f}s"/>'
        for _ in range(7)
    )
    body = f"""<defs>{cosmic_gradient("cosmic")}
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1a46"/><stop offset=".5" stop-color="{PANEL}"/><stop offset="1" stop-color="#1c1240"/></linearGradient>
<radialGradient id="wedge" cx="1200" cy="330" r="420" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{AQUA}" stop-opacity=".42"/><stop offset="1" stop-color="{AQUA}" stop-opacity="0"/></radialGradient>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="28"/></clipPath></defs>
<g clip-path="url(#frame)" class="rise">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
{stars(W, H, 50, 21, 1.2)}
<g opacity=".9">
  {''.join(f'<circle cx="1200" cy="330" r="{rr}" fill="none" stroke="rgba(103,232,249,0.12)" stroke-dasharray="3 6"/>' for rr in (120, 220, 320))}
  <g class="sweep"><path d="M1200 330 L780 330 A420 420 0 0 1 800 200 Z" fill="url(#wedge)"/><line x1="1200" y1="330" x2="780" y2="330" stroke="{AQUA}" stroke-opacity=".7" stroke-width="1.5"/></g>
  {blips}
</g>
<rect x="40" y="36" width="92" height="24" rx="12" fill="rgba(103,232,249,0.1)" stroke="rgba(103,232,249,0.4)"/>
<text x="86" y="52" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="1.5" fill="{AQUA}">FEATURED</text>
<text x="146" y="52" font-family="{MONO}" font-size="11" letter-spacing="1.5" fill="{AQUA}">{escape(f["kicker"].split(" · ", 1)[1].upper())}</text>
<text x="40" y="100" font-family="{DISPLAY}" font-weight="700" font-size="36" letter-spacing="-.5" fill="#fff"><tspan fill="url(#cosmic)">LiDAR</tspan> Interactive Touch Wall</text>
{body_lines}
<line x1="40" y1="210" x2="790" y2="210" stroke="rgba(255,255,255,0.1)"/>
{''.join(metrics)}
{stack_row}
<text x="{W - 40}" y="{H - 30}" text-anchor="end" font-family="{MONO}" font-size="13" fill="{AQUA}">View showcase ↗</text>
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="28" fill="none" stroke="rgba(255,255,255,0.12)"/>"""
    write(f["file"], svg(W, H, body, style, "Featured: LiDAR Interactive Touch Wall"))


# ───────────────────────────── now / exploring ─────────────────────────────

def now():
    W, H = 1200, 170
    style = CARD_CSS + """
.orb { transform-box: fill-box; transform-origin: center; animation: orb 6s linear infinite; }
@keyframes orb { to { transform: rotate(360deg); } }
"""
    cw = (W - 2 * 20) / 3
    cards = []
    for i, (title, sub, color) in enumerate(NOW):
        x = i * (cw + 20)
        cards.append(
            f'<g class="rise" style="animation-delay:{i * 0.12:.2f}s">'
            f'<rect x="{x + .5:.1f}" y=".5" width="{cw - 1:.1f}" height="{H - 1}" rx="22" fill="{PANEL}" stroke="rgba(255,255,255,0.1)"/>'
            f'<g transform="translate({x + 50:.1f},62)"><circle r="20" fill="{color}" fill-opacity=".14"/><circle r="7" fill="{color}"/>'
            f'<g class="orb"><circle r="20" fill="none" stroke="{color}" stroke-opacity=".5" stroke-dasharray="3 5"/><circle cx="20" cy="0" r="3" fill="{color}"/></g></g>'
            f'<text x="{x + 28:.1f}" y="118" font-family="{DISPLAY}" font-weight="700" font-size="19" fill="#fff">{escape(title)}</text>'
            f'<text x="{x + 28:.1f}" y="143" font-family="{DISPLAY}" font-size="14" fill="{SLATE_400}">{escape(sub)}</text></g>'
        )
    write("now.svg", svg(W, H, "".join(cards), style, "Currently exploring: " + ", ".join(t for t, _, _ in NOW)))


# ───────────────────────────── footer ─────────────────────────────

def footer():
    W, H = 1200, 240
    style = STAR_CSS + """
.spin { transform-box: view-box; transform-origin: 600px 820px; animation: spin 30s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
.rise { opacity: 0; animation: rise .9s cubic-bezier(.22,1,.36,1) forwards; }
@keyframes rise { from { opacity: 0; transform: translateY(18px); } to { opacity: 1; transform: none; } }
"""
    body = f"""<defs>{cosmic_gradient("cosmic")}
<radialGradient id="pl" cx="600" cy="820" r="620" gradientUnits="userSpaceOnUse"><stop offset=".78" stop-color="#0c1130"/><stop offset=".93" stop-color="#1e3aaf"/><stop offset="1" stop-color="{NOVA_400}"/></radialGradient>
<radialGradient id="atm" cx="600" cy="820" r="680" gradientUnits="userSpaceOnUse"><stop offset=".88" stop-color="{NOVA_500}" stop-opacity=".0"/><stop offset=".92" stop-color="{NOVA_500}" stop-opacity=".35"/><stop offset="1" stop-color="{NOVA_500}" stop-opacity="0"/></radialGradient>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="24"/></clipPath></defs>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="{SPACE_950}"/>
{stars(W, H, 70, 33, 1.3)}
<circle cx="600" cy="820" r="680" fill="url(#atm)"/>
<circle cx="600" cy="820" r="620" fill="url(#pl)"/>
<g class="spin"><circle cx="600" cy="168" r="4" fill="{AQUA}"/><circle cx="600" cy="168" r="11" fill="{AQUA}" opacity=".25"/></g>
<text x="600" y="64" text-anchor="middle" class="rise" font-family="{MONO}" font-size="13" letter-spacing="4" fill="{AQUA}">NEXT STOP</text>
<text x="600" y="110" text-anchor="middle" class="rise" style="animation-delay:.12s" font-family="{DISPLAY}" font-weight="800" font-size="40" letter-spacing="-1" fill="#fff">Your inbox. <tspan fill="url(#cosmic)">Say hi.</tspan></text>
<text x="600" y="148" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{SLATE_500}">thanks for visiting · this README shares its look with my portfolio</text>
</g>"""
    write("footer.svg", svg(W, H, body, style, "Next stop: your inbox. Say hi."))


if __name__ == "__main__":
    header()
    divider()
    for key in SECTIONS:
        section(key)
    stack()
    featured()
    for c in CARDS:
        card(c)
    now()
    footer()
