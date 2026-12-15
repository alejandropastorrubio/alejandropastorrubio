#!/usr/bin/env python3
"""Generates the SVG artwork used by the profile README.

    python3 build.py

Every image is written twice (light and dark) to assets/. Display type is
embedded as outlines from tools/outlines.json; regenerate that file on macOS
with `swift tools/outline.swift < tools/texts.json > tools/outlines.json`
after editing tools/texts.json.
"""
import json
import math
import pathlib

ROOT = pathlib.Path(__file__).parent
ASSETS = ROOT / "assets"
OUTLINES = json.loads((ROOT / "tools" / "outlines.json").read_text())

THEMES = {
    "light": dict(bg="#f6f3ea", border="#e2dccb", ink="#17233f", muted="#5f6b85",
                  faint="#cbc4b1", gold="#9a7212"),
    "dark": dict(bg="#0f1729", border="#26334f", ink="#f2eee3", muted="#93a0bd",
                 faint="#33415f", gold="#dcb65c"),
}
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"


def outline(key, x, y, fill):
    return f'<path transform="translate({x} {y})" fill="{fill}" d="{OUTLINES[key]["d"]}"/>'


def svg(width, height, title, desc, body, t, extra_css=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="t d">
<title id="t">{title}</title>
<desc id="d">{desc}</desc>
<style>
.eyebrow{{font:600 19px {SANS};letter-spacing:.18em}}
.label{{font:500 16px {MONO}}}
.note{{font:500 15px {SANS}}}
{extra_css}</style>
<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="20" fill="{t['bg']}" stroke="{t['border']}"/>
{body}
</svg>
"""


# ---------------------------------------------------------------- hero

def hero(t):
    main = [(770, 152), (902, 88), (1042, 142), (1132, 252), (992, 332)]
    labels = [("plan", 752, 157, "end"), ("retrieve", 902, 62, "middle"),
              ("act", 1042, 116, "middle"), ("verify", 1150, 257, "start"),
              ("answer", 992, 366, "middle")]
    side = {"memory": (842, 262), "tools": (1172, 92), "trace": (1168, 356)}
    side_edges = [((770, 152), side["memory"]), (side["memory"], (992, 332)),
                  ((1042, 142), side["tools"]), ((1132, 252), side["trace"])]
    side_labels = [("memory", 842, 292, "middle"), ("tools", 1172, 68, "middle"),
                   ("trace", 1168, 386, "middle")]

    path = "M" + " L".join(f"{x} {y}" for x, y in main)
    b = []
    b.append(f'<text x="72" y="98" class="eyebrow" fill="{t["muted"]}">AI ENGINEER '
             f'<tspan fill="{t["gold"]}">/</tspan> LONDON</text>')
    b.append(outline("name1", 68, 200, t["ink"]))
    b.append(outline("name2", 68, 294, t["ink"]))
    b.append(f'<text x="72" y="350" font-family="{SANS}" font-size="25" fill="{t["muted"]}">'
             "LLM agents, RAG and machine learning in production</text>")

    for (x1, y1), (x2, y2) in side_edges:
        b.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{t["faint"]}" stroke-width="1.5"/>')
    # verify loops back to plan when a check fails
    b.append(f'<path d="M1132 252 Q 950 236 770 152" fill="none" stroke="{t["muted"]}" '
             'stroke-width="1.5" stroke-dasharray="3 7" stroke-linecap="round" opacity=".7"/>')
    b.append(f'<path d="{path}" fill="none" stroke="{t["gold"]}" stroke-width="2.25" '
             'stroke-linejoin="round" stroke-linecap="round"/>')
    for x, y in side.values():
        b.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{t["bg"]}" stroke="{t["muted"]}" stroke-width="1.5"/>')
    for i, (x, y) in enumerate(main):
        last = i == len(main) - 1
        b.append(f'<circle cx="{x}" cy="{y}" r="{9 if last else 7.5}" '
                 f'fill="{t["gold"] if last else t["bg"]}" stroke="{t["gold"]}" stroke-width="2.25"/>')
    for text, x, y, anchor in labels:
        b.append(f'<text x="{x}" y="{y}" class="label" text-anchor="{anchor}" fill="{t["ink"]}">{text}</text>')
    for text, x, y, anchor in side_labels:
        b.append(f'<text x="{x}" y="{y}" class="label" text-anchor="{anchor}" fill="{t["muted"]}">{text}</text>')
    b.append(f'<circle r="4.5" fill="{t["ink"]}" class="run">'
             f'<animateMotion dur="7s" repeatCount="indefinite" path="{path}" '
             'calcMode="linear"/>'
             '<animate attributeName="opacity" dur="7s" repeatCount="indefinite" '
             'values="0;1;1;0" keyTimes="0;0.06;0.92;1"/></circle>')
    return svg(1280, 420, "Alejandro Pastor Rubio, AI Engineer, London",
               "LLM agents, RAG and machine learning in production. A diagram of an agent "
               "loop: plan, retrieve, act, verify, answer, with a retry path from verify back to plan.",
               "\n".join(b), t,
               "@media (prefers-reduced-motion:reduce){.run{display:none}}\n")


# ---------------------------------------------------------------- covers

W, H = 800, 360
MX, MY, MS = 314, 94, 1.12  # origin and scale of the motif area (396 x 216 before scaling)


def tick(cx, cy, colour, r=9):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{colour}" stroke-width="1.75"/>'
            f'<path d="M{cx - 4} {cy + .5} l3 3 l5.5 -6.5" fill="none" stroke="{colour}" '
            'stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"/>')


def cross(cx, cy, colour, r=9):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{colour}" stroke-width="1.75"/>'
            f'<path d="M{cx - 3.5} {cy - 3.5} l7 7 M{cx + 3.5} {cy - 3.5} l-7 7" fill="none" '
            f'stroke="{colour}" stroke-width="1.75" stroke-linecap="round"/>')


def query(cx, cy, colour, r=9):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{colour}" stroke-width="1.75" '
            'stroke-dasharray="3 3"/>'
            f'<circle cx="{cx}" cy="{cy}" r="1.6" fill="{colour}"/>')


def cover(t, eyebrow, award, words, motif, title, desc):
    b = [f'<text x="44" y="64" class="eyebrow" fill="{t["gold"] if award else t["muted"]}">{eyebrow}</text>']
    baseline = 316 - 58 * (len(words) - 1)
    for i, key in enumerate(words):
        b.append(outline(key, 41, baseline + 58 * i, t["ink"]))
    b.append(f'<g transform="translate({MX} {MY}) scale({MS})">{motif}</g>')
    return svg(W, H, title, desc, "\n".join(b), t)


def motif_marx(t):
    """Speech in, checked claims out."""
    bars, claims = [], []
    spans = [(4, 10), (16, 22), (28, 35)]
    verdicts = [tick, tick, cross]
    for i in range(40):
        env = 0.35 + 0.65 * abs(math.sin(i * 0.37 + 0.6))
        h = 10 + 78 * env * (0.55 + 0.45 * abs(math.sin(i * 1.93 + 1.1)))
        hot = any(a <= i <= z for a, z in spans)
        bars.append(f'<rect x="{i * 10}" y="{58 - h / 2:.1f}" width="5" height="{h:.1f}" rx="2.5" '
                    f'fill="{t["gold"] if hot else t["muted"]}" opacity="{1 if hot else .55}"/>')
    for (a, z), verdict in zip(spans, verdicts):
        cx = (a + z) / 2 * 10 + 2.5
        won = verdict is tick
        colour = t["gold"] if won else t["muted"]
        claims.append(f'<line x1="{cx}" y1="112" x2="{cx}" y2="150" stroke="{t["faint"]}" stroke-width="1.5"/>')
        claims.append(f'<rect x="{cx - 48}" y="150" width="96" height="38" rx="19" fill="none" '
                      f'stroke="{t["faint"]}" stroke-width="1.5"/>')
        claims.append(verdict(cx - 28, 169, colour))
        claims.append(f'<rect x="{cx - 10}" y="166" width="44" height="6" rx="3" fill="{t["faint"]}"/>')
    return "".join(bars + claims)


def motif_beforepay(t):
    """A payment link, and the part of it that says who is paid."""
    a, b, c = OUTLINES["url_a"]["w"], OUTLINES["url_b"]["w"], OUTLINES["url_c"]["w"]
    x0 = (396 - (a + b + c)) / 2
    m = [f'<rect x="0" y="6" width="396" height="50" rx="25" fill="none" stroke="{t["faint"]}" stroke-width="1.5"/>',
         outline("url_a", round(x0, 1), 38, t["muted"]),
         outline("url_b", round(x0 + a, 1), 38, t["gold"]),
         outline("url_c", round(x0 + a + b, 1), 38, t["muted"]),
         f'<path d="M{x0 + a:.1f} 70 v8 h{b:.1f} v-8" fill="none" stroke="{t["gold"]}" stroke-width="1.75" '
         'stroke-linecap="round" stroke-linejoin="round"/>',
         f'<text x="{x0 + a + b / 2:.1f}" y="103" class="note" text-anchor="middle" fill="{t["gold"]}">'
         "who actually gets paid</text>"]
    # report: verified, warning, cannot verify
    rows = [(tick, t["ink"], 120), (cross, t["gold"], 92), (query, t["muted"], 140)]
    for i, (icon, colour, width) in enumerate(rows):
        y = 142 + i * 31
        m.append(icon(66, y, colour))
        m.append(f'<rect x="90" y="{y - 3}" width="{width}" height="6" rx="3" fill="{t["faint"]}"/>')
    # QR finder pattern, the other way a link arrives
    q = 300
    cells = ["1111111", "1000001", "1011101", "1011101", "1011101", "1000001", "1111111"]
    for r, row in enumerate(cells):
        for col, v in enumerate(row):
            if v == "1":
                m.append(f'<rect x="{q + col * 13}" y="{128 + r * 13}" width="11" height="11" rx="2" '
                         f'fill="{t["muted"]}" opacity=".75"/>')
    return "".join(m)


def motif_naga(t):
    """Several calls about one flood become one incident, then dispatch."""
    calls = [(38, 34), (20, 108), (62, 178)]
    hub = (206, 108)
    units = [(366, 52), (366, 164)]
    m = []
    for x, y in calls:
        m.append(f'<line x1="{x}" y1="{y}" x2="{hub[0]}" y2="{hub[1]}" stroke="{t["faint"]}" stroke-width="1.5"/>')
    for x, y in units:
        m.append(f'<line x1="{hub[0]}" y1="{hub[1]}" x2="{x}" y2="{y}" stroke="{t["gold"]}" stroke-width="2"/>')
    for x, y in calls:
        for r, o in ((20, .35), (13, .6)):
            m.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{t["muted"]}" stroke-width="1.25" opacity="{o}"/>')
        m.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{t["muted"]}"/>')
    m.append(f'<circle cx="{hub[0]}" cy="{hub[1]}" r="24" fill="none" stroke="{t["gold"]}" stroke-width="1.25" opacity=".45"/>')
    m.append(f'<circle cx="{hub[0]}" cy="{hub[1]}" r="11" fill="{t["gold"]}"/>')
    for x, y in units:
        m.append(f'<rect x="{x - 11}" y="{y - 11}" width="22" height="22" rx="6" fill="{t["bg"]}" '
                 f'stroke="{t["gold"]}" stroke-width="2"/>')
    for k, y in enumerate((204, 216)):
        d = f"M0 {y}" + "".join(f" q 16.5 {-7 if (i + k) % 2 == 0 else 7} 33 0" for i in range(12))
        m.append(f'<path d="{d}" fill="none" stroke="{t["faint"]}" stroke-width="1.5" stroke-linecap="round"/>')
    return "".join(m)


def motif_shift(t):
    """The same signal sampled at two offsets gives two different outputs."""
    def f(x):
        return 66 - 44 * math.sin(x * 0.036 + 0.4) - 16 * math.sin(x * 0.11 + 1.3)

    pts = " ".join(f"{x},{f(x):.1f}" for x in range(0, 397, 4))
    m = [f'<polyline points="{pts}" fill="none" stroke="{t["muted"]}" stroke-width="1.75" opacity=".7"/>']
    rows = [(0, t["ink"], 152), (14, t["gold"], 188)]
    for offset, colour, row_y in rows:
        for k in range(10):
            x = 16 + k * 40 + offset
            y = f(x)
            m.append(f'<line x1="{x}" y1="{y:.1f}" x2="{x}" y2="128" stroke="{colour}" stroke-width="1" opacity=".35"/>')
            m.append(f'<circle cx="{x}" cy="{y:.1f}" r="4.5" fill="{t["bg"]}" stroke="{colour}" stroke-width="2"/>')
            level = 0.12 + 0.88 * (1 - (y - 6) / 120)
            m.append(f'<rect x="{2 + k * 40}" y="{row_y}" width="32" height="20" rx="4" '
                     f'fill="{colour}" opacity="{max(.08, min(1, level)):.2f}"/>')
    return "".join(m)


COVERS = {
    "marx": dict(eyebrow="1ST PLACE &#183; MISTRAL HACKATHON LONDON", award=True, words=["marx"],
                 motif=motif_marx, title="Marx",
                 desc="A speech waveform with three highlighted claims, each dropping to a verdict: two confirmed, one refuted."),
    "beforepay": dict(eyebrow="TOP 5 &#183; FINTECH HACKATHON LONDON", award=True, words=["beforepay"],
                      motif=motif_beforepay, title="BeforePay",
                      desc="A payment link with the registrable domain highlighted as who actually gets paid, above a short report and a QR code."),
    "naga": dict(eyebrow="VOICE AGENTS &#183; OPENAI REALTIME API", award=False, words=["naga"],
                 motif=motif_naga, title="naga",
                 desc="Three emergency calls converge on one incident, which dispatches two response units."),
    "shift": dict(eyebrow="PAPER AND CODE &#183; PYTORCH", award=False, words=["shift1", "shift2"],
                  motif=motif_shift, title="Shift invariance by design",
                  desc="One signal sampled at two offsets, producing two different rows of downsampled values."),
}


def main():
    ASSETS.mkdir(exist_ok=True)
    for name, t in THEMES.items():
        (ASSETS / f"hero-{name}.svg").write_text(hero(t))
        for key, c in COVERS.items():
            art = cover(t, c["eyebrow"], c["award"], c["words"], c["motif"](t), c["title"], c["desc"])
            (ASSETS / f"cover-{key}-{name}.svg").write_text(art)
    print("wrote", len(list(ASSETS.glob("*.svg"))), "files to", ASSETS)


if __name__ == "__main__":
    main()
