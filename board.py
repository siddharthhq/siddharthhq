"""Draws the profile circuit board and cuts it into clickable tiles. Run: python3 board.py"""
import xml.dom.minidom
from pathlib import Path

W, HERO, ROW, FOOT = 840, 320, 196, 64
H = HERO + 3 * ROW + FOOT

LETTERS = {  # 64 x 100 grid, 45-degree corners like real copper tracks
    "S": ["M64 0H16L0 16V34L16 50H48L64 66V84L48 100H0"],
    "I": ["M0 0V100"],
    "D": ["M0 0H44L64 20V80L44 100H0Z"],
    "H": ["M0 0V100", "M64 0V100", "M0 50H64"],
    "A": ["M0 100V20L20 0H44L64 20V100", "M0 58H64"],
    "R": ["M0 100V0H48L64 16V38L48 54H0", "M36 54L64 82V100"],
    "T": ["M0 0H64", "M32 0V100"],
}

GLYPHS = {
    "secagent": """<path d="M38 6L66 16V38C66 54 54 65 38 72C22 65 10 54 10 38V16Z" fill="#0b3b3c" stroke="#e3b45c" stroke-width="3"/>
<path class="tick" d="M25 38L35 48L53 28" fill="none" stroke="#8ff0df" stroke-width="5"/>
<circle class="hit" cx="38" cy="38" r="6" fill="#ff6b4a"/>""",
    "boardlens": """<rect x="4" y="10" width="68" height="56" rx="4" fill="#0b3b3c" stroke="#1d6b6a" stroke-width="2"/>
<path d="M14 56H30V40H52V22H62" fill="none" stroke="#e3b45c" stroke-width="3"/>
<rect x="12" y="18" width="20" height="14" fill="#e3b45c"/><rect x="44" y="44" width="20" height="14" fill="#eef3e6"/>
<g class="lens"><circle cx="22" cy="25" r="15" fill="#8ff0df" fill-opacity=".28" stroke="#8ff0df" stroke-width="3"/><path d="M33 36L42 45" stroke="#8ff0df" stroke-width="5"/></g>""",
    "room": """<path d="M38 4L72 21V53L38 36Z" fill="#1d6b6a"/><path class="wall" d="M38 4L4 21V53L38 36Z" fill="#e3b45c"/>
<path d="M38 36L72 53L38 71L4 53Z" fill="#eef3e6"/><path class="sofa" d="M22 42L40 51V60L32 64L14 55V46Z" fill="#ff6b4a"/>
<path d="M50 18L62 24V36L50 30Z" fill="#8ff0df"/>""",
    "blast": """<circle class="ring" cx="38" cy="38" r="34"/><circle class="ring r2" cx="38" cy="38" r="34"/><circle class="ring r3" cx="38" cy="38" r="34"/>
<circle cx="38" cy="38" r="7" fill="#ff6b4a"/>""",
    "drishti": """<circle cx="38" cy="38" r="34" fill="#0b3b3c" stroke="#1d6b6a" stroke-width="2"/><circle cx="38" cy="38" r="19" fill="none" stroke="#1d6b6a" stroke-width="2"/>
<g class="sweep"><path d="M38 38V4A34 34 0 0 1 67 21Z" fill="#8ff0df" fill-opacity=".45"/></g>
<rect class="blip" x="52" y="22" width="7" height="7" fill="#ff6b4a"/><rect class="blip r2" x="22" y="48" width="7" height="7" fill="#ff6b4a"/>""",
    "climate": "".join(
        f'<rect class="bar" style="animation-delay:-{i * .7:.1f}s" x="{4 + i * 14}" y="{70 - h}" width="10" height="{h}" fill="{c}"/>'
        for i, (h, c) in enumerate([(22, "#8ff0df"), (34, "#eef3e6"), (46, "#e3b45c"), (58, "#f08f4f"), (66, "#ff6b4a")])),
}

CHIPS = [
    ("secagent", "secagent", ["Attacks your app in a sandbox,", "proves the bug, writes a fix,", "then replays the attack."]),
    ("boardlens", "BoardLens", ["Point at any part of a circuit", "board. See what it is and", "why it’s there."]),
    ("room", "Room Playground", ["Design a real-size 3D room", "by talking to an AI."]),
    ("blast", "Blast Radius", ["Scores AI agent actions by", "how hard they are to undo,", "not just by confidence."]),
    ("drishti", "DrishtiSAR", ["Spots new construction in", "radar images. A prototype,", "on synthetic scenes."]),
    ("climate", "Climate Risk India", ["0–100 risk scores for 32", "Indian cities. I built the", "drought module."]),
]

STYLE = """
text{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif;fill:#eef3e6}
.track{fill:none;stroke:#1d6b6a;stroke-width:4}
.pulse{fill:none;stroke:#8ff0df;stroke-width:4;stroke-linecap:round;stroke-dasharray:5 95;stroke-dashoffset:5;animation:run 5s linear infinite}
.name{fill:none;stroke:#e3b45c;stroke-width:13;stroke-linejoin:round;stroke-linecap:round}
.shine{fill:none;stroke:#fff3d0;stroke-width:5;stroke-linecap:round;stroke-dasharray:16 84;stroke-dashoffset:16;animation:shine 5s ease-in-out infinite}
.ring{fill:none;stroke:#ff6b4a;stroke-width:3;transform-origin:38px 38px;animation:ring 3.6s ease-out infinite}
.r2{animation-delay:-1.2s}.r3{animation-delay:-2.4s}
.sweep{transform-origin:38px 38px;animation:spin 4s linear infinite}
.blip{animation:blink 2.4s ease-in-out infinite}
.bar{transform-box:fill-box;transform-origin:bottom;animation:grow 3.5s ease-in-out infinite}
.lens{animation:lens 7s ease-in-out infinite}
.wall{animation:wall 9s ease-in-out infinite}.sofa{animation:sofa 9s ease-in-out infinite}
.hit{opacity:0;animation:hit 4s ease-in infinite}.tick{animation:tick 4s linear infinite}
@keyframes run{from{stroke-dashoffset:5}to{stroke-dashoffset:-100}}
@keyframes shine{0%{stroke-dashoffset:16}45%,100%{stroke-dashoffset:-100}}
@keyframes ring{from{transform:scale(.2);opacity:1}to{transform:scale(1);opacity:0}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes blink{50%{opacity:.15}}
@keyframes grow{50%{transform:scaleY(.55)}}
@keyframes lens{0%,25%,100%{transform:translate(0,0)}45%,75%{transform:translate(32px,26px)}}
@keyframes wall{0%,28%,100%{fill:#e3b45c}34%,61%{fill:#7fb7a6}67%,94%{fill:#d98a72}}
@keyframes sofa{0%,28%,100%{fill:#ff6b4a}34%,61%{fill:#e3b45c}67%,94%{fill:#12494a}}
@keyframes hit{0%{transform:translate(-52px,-26px);opacity:0}8%{opacity:1}34%{transform:translate(0,0);opacity:1}38%,100%{transform:translate(0,0);opacity:0}}
@keyframes tick{0%,36%{opacity:0}42%,92%{opacity:1}100%{opacity:0}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.pulse,.shine{display:none}}
"""


def via(x, y, r=7):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="#e3b45c"/><circle cx="{x}" cy="{y}" r="{r * .45:.1f}" fill="#062426"/>'


def name():
    out, x = [], 52
    for i, ch in enumerate("SIDDHARTH"):
        for d in LETTERS[ch]:
            out.append(f'<g transform="translate({x} 102)"><path class="name" d="{d}"/>'
                       f'<path class="shine" pathLength="100" style="animation-delay:{i * .16:.2f}s" d="{d}"/></g>')
        x += 28 + (0 if ch == "I" else 64)
    return "".join(out)


def tracks():
    """Six nested tracks: letter foot -> centre channel -> chip. Order keeps them from ever crossing."""
    out = []
    left = [(144, 400, 282), (264, 408, 262), (356, 416, 242)]
    right = [(664, 440, 282), (604, 432, 262), (512, 424, 242)]
    for side, routes in ((1, left), (-1, right)):
        for row, (sx, cx, y) in enumerate(routes):
            pin = HERO + row * ROW + ROW // 2
            end = 390 if side == 1 else 450
            d = (f"M{sx} 202V{y - 12}L{sx + 12 * side} {y}H{cx - 12 * side}L{cx} {y + 12}"
                 f"V{pin - 8}L{cx - 8 * side} {pin}H{end}")
            out.append(f'<path class="track" d="{d}"/><path class="pulse" pathLength="100" '
                       f'style="animation-delay:-{row * 1.3 + (side < 0) * .7:.1f}s" d="{d}"/>' + via(sx, 202))
    return "".join(out)


def chip(i, key, title, lines):
    x = 40 if i % 2 == 0 else 452
    y = HERO + i // 2 * ROW + 20
    h = ROW - 40
    pins = "".join(f'<rect x="{px}" y="{y + 14 + p * 20}" width="12" height="9" rx="1.5" fill="#e3b45c"/>'
                   for px in (x - 10, x + 346) for p in range(7))
    top = y + 57 if len(lines) == 3 else y + 67
    text = "".join(f'<text x="{x + 112}" y="{top + 26 + n * 21}" font-size="15.5" fill-opacity=".86">{t}</text>'
                   for n, t in enumerate(lines))
    return (f'{pins}<rect x="{x}" y="{y}" width="348" height="{h}" rx="7" fill="#12191b" stroke="#2b3a3c" stroke-width="1.5"/>'
            f'<circle cx="{x + 14}" cy="{y + 14}" r="4" fill="#2b3a3c"/>'
            f'<g transform="translate({x + 20} {y + 40})">{GLYPHS[key]}</g>'
            f'<text x="{x + 112}" y="{top - 5}" font-size="23" font-weight="700">{title}</text>{text}')


def board():
    holes = "".join(via(x, 32, 12) for x in (32, W - 32))
    stitching = "".join(via(x, y, 3.5) for y in range(HERO, H - FOOT + 1, ROW) for x in (20, W - 20))
    fingers = "".join(f'<rect x="{x}" y="{H - 40}" width="20" height="40" fill="#e3b45c"/>' for x in range(50, W - 60, 30))
    return (f'<path d="M0 {H}V16A16 16 0 0 1 16 0H{W - 16}A16 16 0 0 1 {W} 16V{H}Z" fill="#0b3b3c"/>'
            f'<text x="{W // 2}" y="62" font-size="25" font-weight="600" text-anchor="middle">I build tools that show their work.</text>'
            + holes + stitching + tracks() + name()
            + "".join(chip(i, *c) for i, c in enumerate(CHIPS)) + fingers)


def tile(file, x, y, w, h, title):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" width="{w}" height="{h}" role="img">'
           f'<title>{title}</title><style>{STYLE}</style>{BODY}</svg>')
    xml.dom.minidom.parseString(svg)  # fails loudly on broken markup
    Path(__file__).with_name("board").joinpath(file + ".svg").write_text(svg, encoding="utf-8")


BODY = board()
tile("top", 0, 0, W, HERO, "Siddharth. I build tools that show their work.")
for i, (key, title, lines) in enumerate(CHIPS):
    tile(key, i % 2 * W // 2, HERO + i // 2 * ROW, W // 2, ROW, f"{title}. {' '.join(lines)}")
tile("edge", 0, H - FOOT, W, FOOT, "Edge connector")
