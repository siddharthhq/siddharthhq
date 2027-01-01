"""Draws terminal.svg: a name lit up inside real commit hashes (hashes.txt). Run: python3 terminal.py"""
import xml.dom.minidom
from pathlib import Path

HERE = Path(__file__).parent
W, PAD, COLS = 840, 26, 110
CW = (W - 2 * PAD) / COLS  # hash grid cell width
FONT = {
    "S": "01111 10000 10000 01110 00001 00001 11110", "I": "1 1 1 1 1 1 1",
    "D": "11110 10001 10001 10001 10001 10001 11110", "H": "10001 10001 10001 11111 10001 10001 10001",
    "A": "01110 10001 10001 11111 10001 10001 10001", "R": "11110 10001 10001 11110 10100 10010 10001",
    "T": "11111 00100 00100 00100 00100 00100 00100",
}
STYLE = """
text{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace;white-space:pre;fill:#d6d9d6}
.h{font-size:12px;fill:#343a36}.n{fill:#0b2415;font-weight:700;animation:in .4s both}.b{fill:#4ee28a;animation:in .4s both}
.c{font-size:14px}.p{fill:#4ee28a}.in{animation:in .01s both}
.cur{fill:#4ee28a;animation:in .01s both,blink 1.1s steps(1) 5 5s}
@keyframes in{from{fill:transparent}}@keyframes blink{50%{fill:transparent}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def name_rows():
    rows = ["0".join(FONT[c].split()[r] for c in "SIDDHARTH") for r in range(7)]
    rows = ["".join(p * 2 for p in row) for row in rows]  # two characters make one square pixel
    return [""] * 2 + [r.center(COLS, "0") for r in rows] + [""] * 2


def grid(y, start):
    stream, out = (HERE / "hashes.txt").read_text().replace("\n", ""), []
    masks = name_rows()
    assert len(stream) >= COLS * len(masks), "not enough commit hashes to fill the grid"
    for r, mask in enumerate(masks):
        chars, mask = stream[r * COLS:(r + 1) * COLS], mask.ljust(COLS, "0")
        spans = "".join(f'<tspan class="n" style="animation-delay:{start + .5 + c * .008:.2f}s">{ch}</tspan>'
                        if mask[c] == "1" else ch for c, ch in enumerate(chars))
        out += [f'<rect class="b" style="animation-delay:{start + .5 + c * .008:.2f}s" x="{PAD + c * CW:.2f}" '
                f'y="{y + r * 15 - 11.5}" width="{2 * CW + .3:.2f}" height="15.3"/>'
                for c in range(COLS - 1) if mask[c] == "1" and mask[:c].count("1") % 2 == 0]
        out.append(f'<text class="h in" style="animation-delay:{start + r * .04:.2f}s" x="{PAD}" y="{y + r * 15}" '
                   f'textLength="{W - 2 * PAD}">{spans}</text>')
    return "".join(out)


def line(y, text, at):
    return f'<text class="c in" style="animation-delay:{at:.2f}s" x="{PAD}" y="{y}" textLength="{len(text) * 8.4:.1f}">{text}</text>'


def prompt(y, cmd, at):
    typed = "".join(f'<tspan class="in" style="animation-delay:{at + i * .035:.2f}s">{ch}</tspan>' for i, ch in enumerate(cmd))
    return (f'<text class="c p in" style="animation-delay:{max(at - .2, 0):.2f}s" x="{PAD}" y="{y}" textLength="16.8">~ $</text>'
            f'<text class="c" x="{PAD + 30}" y="{y}" textLength="{len(cmd) * 8.4:.1f}">{typed}</text>' if cmd else
            f'<text class="c p in" style="animation-delay:{at}s" x="{PAD}" y="{y}" textLength="16.8">~ $</text>'
            f'<rect class="cur" style="animation-delay:{at}s,{at}s" x="{PAD + 30}" y="{y - 12}" width="8.4" height="16"/>')


body = (prompt(40, "git log --format=%H", .2) + grid(68, 1.0)
        + prompt(262, "cat about.txt", 2.9)
        + line(286, "Hi, I'm Siddharth. I like building things and seeing if they work.", 3.5)
        + line(307, "Mostly AI apps, some 3D, some machine learning. Python and JavaScript.", 3.6)
        + prompt(341, "", 4.0))
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 366" width="{W}" height="366" role="img">'
       f'<title>Siddharth, spelled out in commit hashes</title><style>{STYLE}</style>'
       f'<rect x=".5" y=".5" width="{W - 1}" height="365" rx="8" fill="#070808" stroke="#2a2f2c"/>{body}</svg>')
xml.dom.minidom.parseString(svg)
(HERE / "terminal.svg").write_text(svg, encoding="utf-8")
