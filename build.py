#!/usr/bin/env python3
"""Generates the SVG artwork used by the profile README.

    python3 build.py

Every image is written twice (light and dark) to assets/. Display type is
embedded as outlines from tools/outlines.json; regenerate that file on macOS
with `swift tools/outline.swift < tools/texts.json > tools/outlines.json`
after editing tools/texts.json.

The hero is a flat projection of the 3D brain in brain/. To refresh it run
`python3 tools/brain_index.py && node tools/brain_points.js` first.

GitHub shows these files as images, so nothing here can use scripts or links:
all movement is CSS or SMIL, and stops under prefers-reduced-motion.
"""
import json
import math
import pathlib

ROOT = pathlib.Path(__file__).parent
ASSETS = ROOT / "assets"
OUTLINES = json.loads((ROOT / "tools" / "outlines.json").read_text())
OUTLINES |= json.loads((ROOT / "tools" / "outlines_brain.json").read_text())
BRAIN = json.loads((ROOT / "tools" / "brain.json").read_text())
STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}.run{display:none}}\n"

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

LOOP = 28.0          # seconds
FOCUS = (930, 186)   # where a visited neuron sits on the image
STOPS = [("marx", "n_marx", "Fact-checks Parliament live. 1st place, Mistral London hackathon"),
         ("beforepay", "n_beforepay", "Shows who gets paid. Top 5, Fintech Hackathon London"),
         ("naga", "n_naga", "Voice agents that turn flood calls into one incident"),
         ("tieout", "n_tieout", "Checks every number an AI gives you against its filing"),
         ("shift", "n_shift", "What a CNN guarantees before any training")]
OPEN, TRAVEL, HOLD = 4.4, 1.5, 2.7


def pct(sec):
    return f"{sec / LOOP * 100:.2f}%"


def flight(centres, zoom, wide):
    """Keyframes that fly a layer from neuron to neuron, pulling back in between."""
    fx, fy = FOCUS

    def on(c, k):
        return f"transform:translate({fx - k * c[0]:.1f}px,{fy - k * c[1]:.1f}px) scale({k})"

    home = "transform:translate(0px,0px) scale(1)"
    kf = [f"0%,{pct(OPEN)}{{{home};animation-timing-function:cubic-bezier(.6,0,.3,1)}}"]
    now = OPEN
    for i, c in enumerate(centres):
        now += TRAVEL
        kf.append(f"{pct(now)},{pct(now + HOLD)}{{{on(c, zoom)};animation-timing-function:ease-in}}")
        now += HOLD
        if i + 1 < len(centres):
            n = centres[i + 1]
            kf.append(f"{pct(now + TRAVEL / 2)}{{{on(((c[0] + n[0]) / 2, (c[1] + n[1]) / 2), wide)};animation-timing-function:ease-out}}")
    kf.append(f"{pct(now + 1.8)},100%{{{home}}}")
    return "".join(kf)


def polyline(pts):
    return "M" + "L".join(f"{x:g} {y:g}" for x, y in pts)


def hero(t):
    dark = t is THEMES["dark"]
    pos = {n["id"]: n["c"] for n in BRAIN["neurons"]}
    centres = [pos[k] for k, _, _ in STOPS]
    css = [f"@keyframes far{{{flight(centres, 2.5, 1.7)}}}@keyframes mid{{{flight(centres, 3.6, 2.1)}}}@keyframes top{{{flight(centres, 5, 2.6)}}}",
           f".far{{animation:far {LOOP}s infinite}}.mid{{animation:mid {LOOP}s infinite}}.top{{animation:top {LOOP}s infinite}}",
           # the cortex thins out while the camera is inside
           f"@keyframes thin{{0%,{pct(OPEN + .3)}{{opacity:1}}{pct(OPEN + TRAVEL)},{pct(LOOP - 2.6)}{{opacity:.2}}{pct(LOOP - 1)},100%{{opacity:1}}}}.thin{{animation:thin {LOOP}s infinite}}",
           f"@keyframes hint{{0%,{pct(OPEN)}{{opacity:1}}{pct(OPEN + .6)},{pct(LOOP - 1.6)}{{opacity:0}}{pct(LOOP - .6)},100%{{opacity:1}}}}.hint{{animation:hint {LOOP}s infinite}}",
           "@keyframes in{from{opacity:0;transform:scale(1.5)}to{opacity:1;transform:none}}.in{transform-origin:930px 222px;animation:in 1.8s cubic-bezier(.15,.7,.2,1) both}",
           "@keyframes flow{to{stroke-dashoffset:-60}}.flow{stroke-dasharray:4 56;animation:flow 1.7s linear infinite}",
           ".d{fill:none;stroke-linecap:round;vector-effect:non-scaling-stroke}.l{fill:none;stroke-linecap:round;stroke-linejoin:round}"]
    b = ['<defs><clipPath id="card"><rect x="1" y="1" width="1278" height="478" rx="19.5"/></clipPath>'
         f'<radialGradient id="halo"><stop offset="0" stop-color="{t["gold"]}" stop-opacity=".75"/><stop offset=".3" stop-color="{t["gold"]}" stop-opacity=".22"/><stop offset="1" stop-color="{t["gold"]}" stop-opacity="0"/></radialGradient>'
         f'<linearGradient id="fade"><stop offset=".76" stop-color="{t["bg"]}"/><stop offset="1" stop-color="{t["bg"]}" stop-opacity="0"/></linearGradient>'
         f'<linearGradient id="foot" x2="0" y2="1"><stop offset="0" stop-color="{t["bg"]}" stop-opacity="0"/><stop offset=".45" stop-color="{t["bg"]}" stop-opacity=".94"/></linearGradient></defs>',
         '<g clip-path="url(#card)">']
    # white matter, slowest layer
    fib = "".join(f"M{a[0]:g} {a[1]:g}Q{m[0]:g} {m[1]:g} {z[0]:g} {z[1]:g}" for a, m, z in BRAIN["fibres"])
    b.append(f'<g class="far"><path class="d" stroke="{t["faint"]}" stroke-width="1" opacity=".55" d="{fib}"/></g>')
    # neurons and synapses
    b.append('<g class="mid">')
    for i, (a, m, z) in enumerate(BRAIN["synapses"]):
        d = f"M{a[0]:g} {a[1]:g}Q{m[0]:g} {m[1]:g} {z[0]:g} {z[1]:g}"
        dur = 2.6 + i % 4 * .5
        b.append(f'<path class="l" stroke="{t["gold"]}" stroke-width="1" opacity=".55" d="{d}"/>'
                 f'<circle class="run" r="1.7" fill="{t["ink"]}"><animateMotion dur="{dur}s" begin="{i * .37:.2f}s" repeatCount="indefinite" path="{d}"/></circle>')
    for w, depth in ((1.7, 0), (1.05, 1), (.65, 2), (.4, 3)):
        d = "".join(polyline(p) for n in BRAIN["neurons"] for p in n["trees"][depth])
        b.append(f'<path class="l" stroke="{t["gold"]}" stroke-width="{w}" opacity="{.95 - depth * .12:.2f}" d="{d}"/>')
        if depth < 2:
            b.append(f'<path class="l flow run" stroke="{t["ink"]}" stroke-width="{w * .6:.2f}" d="{d}"/>')
    for n in BRAIN["neurons"]:
        x, y = n["c"]
        b.append(f'<circle cx="{x}" cy="{y}" r="17" fill="url(#halo)"/><circle cx="{x}" cy="{y}" r="4.4" fill="{t["gold"]}"/><circle cx="{x}" cy="{y}" r="1.7" fill="{t["ink"] if dark else t["bg"]}"/>')
    b.append("</g>")
    # cortex, nearest layer
    b.append('<g class="top"><g class="thin">')
    sul = "".join(polyline(p) for p in BRAIN["sulci"])
    b.append(f'<path class="d in" style="animation-delay:.5s" stroke="{t["muted"]}" stroke-width="1" opacity=".5" d="{sul}"/>')
    looks = [(t["muted"], .28, 1.4), (t["muted"], .6, 1.6), (t["ink"], .62, 1.9), (t["ink"], .95, 2.2)]
    for g, group in enumerate(BRAIN["dots"]):
        b.append(f'<g class="in" style="animation-delay:{g * .16:.2f}s">')
        for (colour, o, w), pts in zip(looks, group):
            d = "".join(f"M{x:g} {y:g}h0" for x, y in pts)
            b.append(f'<path class="d" stroke="{colour}" stroke-width="{w}" opacity="{o}" d="{d}"/>')
        b.append("</g>")
    b.append("</g></g>")
    # text stays still and readable from the first frame
    b.append('<rect width="740" height="480" fill="url(#fade)"/>')
    b.append(f'<g class="cap"><rect x="560" y="330" width="720" height="150" fill="url(#foot)"/></g>')
    css.append(f"@keyframes cap{{0%,{pct(OPEN + .6)}{{opacity:0}}{pct(OPEN + TRAVEL)},{pct(LOOP - 3.2)}{{opacity:1}}{pct(LOOP - 2.4)},100%{{opacity:0}}}}.cap{{opacity:0;animation:cap {LOOP}s infinite}}")
    for i, (_, key, line) in enumerate(STOPS):
        a = OPEN + i * (TRAVEL + HOLD) + TRAVEL
        css.append(f"@keyframes s{i}{{0%,{pct(a - .5)}{{opacity:0;transform:translateY(12px)}}{pct(a)},{pct(a + HOLD)}{{opacity:1;transform:none}}{pct(a + HOLD + .4)},100%{{opacity:0;transform:translateY(-8px)}}}}.s{i}{{opacity:0;animation:s{i} {LOOP}s infinite}}")
        b.append(f'<g class="s{i}">{outline(key, round(FOCUS[0] - OUTLINES[key]["w"] / 2, 1), 408, t["ink"])}'
                 f'<text x="{FOCUS[0]}" y="442" text-anchor="middle" font-family="{SANS}" font-size="19" fill="{t["muted"]}">{line}</text></g>')
    b.append(outline("name1", 60, 178, t["ink"]) + outline("name2", 60, 270, t["ink"]))
    b.append(f'<text x="64" y="324" font-family="{SANS}" font-size="25" fill="{t["ink"]}">AI engineer in London</text>')
    b.append(f'<text x="64" y="358" font-family="{SANS}" font-size="21" fill="{t["muted"]}">LLM agents, RAG and machine learning in production</text>')
    b.append(f'<text x="64" y="426" font-family="{SANS}" font-size="19" font-weight="600" fill="{t["gold"]}">Each neuron is a project. Click to travel through it</text>')
    b.append("</g>")
    return svg(1280, 480, "Alejandro Pastor Rubio, AI engineer in London",
               "LLM agents, RAG and machine learning in production. A brain made of points, where each glowing "
               "neuron is a project. The view flies into Marx, BeforePay, naga, tieout and Shift invariance.",
               "\n".join(b), t, "\n".join(css) + "\n" + STILL)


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


def cover(t, eyebrow, award, words, motif, title, desc, css=""):
    b = [f'<text x="44" y="64" class="eyebrow" fill="{t["gold"] if award else t["muted"]}">{eyebrow}</text>']
    baseline = 316 - 58 * (len(words) - 1)
    for i, key in enumerate(words):
        b.append(outline(key, 41, baseline + 58 * i, t["ink"]))
    b.append(f'<g transform="translate({MX} {MY}) scale({MS})">{motif}</g>')
    return svg(W, H, title, desc, "\n".join(b), t, css + STILL)


def motif_marx(t):
    """Speech in, checked claims out."""
    bars, claims = [], []
    spans = [(4, 10), (16, 22), (28, 35)]
    verdicts = [tick, tick, cross]
    for i in range(40):
        env = 0.35 + 0.65 * abs(math.sin(i * 0.37 + 0.6))
        h = 10 + 78 * env * (0.55 + 0.45 * abs(math.sin(i * 1.93 + 1.1)))
        hot = any(a <= i <= z for a, z in spans)
        k = next((n for n, (a, z) in enumerate(spans) if a <= i <= z), 0)
        bars.append(f'<g class="h{k}">' if hot else "<g>")
        bars.append(f'<rect class="eq" style="animation-duration:{.8 + i * 7 % 5 * .13:.2f}s;animation-delay:-{i * 13 % 10 * .11:.2f}s" '
                    f'x="{i * 10}" y="{58 - h / 2:.1f}" width="5" height="{h:.1f}" rx="2.5" '
                    f'{"" if hot else f"""fill="{t['muted']}" """}opacity="{1 if hot else .55}"/></g>')
    for n, ((a, z), verdict) in enumerate(zip(spans, verdicts)):
        cx = (a + z) / 2 * 10 + 2.5
        won = verdict is tick
        colour = t["gold"] if won else t["muted"]
        claims.append(f'<g class="c{n}">')
        claims.append(f'<line x1="{cx}" y1="112" x2="{cx}" y2="150" stroke="{t["faint"]}" stroke-width="1.5"/>')
        claims.append(f'<rect x="{cx - 48}" y="150" width="96" height="38" rx="19" fill="none" '
                      f'stroke="{t["faint"]}" stroke-width="1.5"/>')
        claims.append(verdict(cx - 28, 169, colour))
        claims.append(f'<rect x="{cx - 10}" y="166" width="44" height="6" rx="3" fill="{t["faint"]}"/></g>')
    return "".join(bars + claims)


def css_marx(t):
    out = ["@keyframes eq{0%,100%{transform:scaleY(1)}50%{transform:scaleY(.45)}}.eq{transform-box:fill-box;transform-origin:center;animation:eq 1s ease-in-out infinite}"]
    for n in range(3):
        a = 10 + n * 16
        out.append(f".h{n}{{fill:{t['gold']};animation:h{n} 9s infinite}}@keyframes h{n}{{0%,{a}%{{fill:{t['muted']}}}{a + 4}%,95%{{fill:{t['gold']}}}100%{{fill:{t['muted']}}}}}"
                   f".c{n}{{animation:c{n} 9s infinite}}@keyframes c{n}{{0%,{a + 4}%{{opacity:0;transform:translateY(-26px)}}{a + 10}%,95%{{opacity:1;transform:none}}100%{{opacity:0}}}}")
    return "".join(out) + "\n"


def motif_beforepay(t):
    """A payment link, and the part of it that says who is paid."""
    a, b, c = OUTLINES["url_a"]["w"], OUTLINES["url_b"]["w"], OUTLINES["url_c"]["w"]
    x0 = (396 - (a + b + c)) / 2
    m = [f'<rect x="0" y="6" width="396" height="50" rx="25" fill="none" stroke="{t["faint"]}" stroke-width="1.5"/>',
         outline("url_a", round(x0, 1), 38, t["muted"]),
         outline("url_b", round(x0 + a, 1), 38, t["gold"]),
         outline("url_c", round(x0 + a + b, 1), 38, t["muted"]),
         f'<rect class="scan run" x="0" y="8" width="3" height="46" fill="{t["gold"]}"/>',
         f'<g class="who"><path d="M{x0 + a:.1f} 70 v8 h{b:.1f} v-8" fill="none" stroke="{t["gold"]}" stroke-width="1.75" '
         'stroke-linecap="round" stroke-linejoin="round"/>',
         f'<text x="{x0 + a + b / 2:.1f}" y="103" class="note" text-anchor="middle" fill="{t["gold"]}">'
         "who actually gets paid</text></g>"]
    # report: verified, warning, cannot verify
    rows = [(tick, t["ink"], 120), (cross, t["gold"], 92), (query, t["muted"], 140)]
    for i, (icon, colour, width) in enumerate(rows):
        y = 142 + i * 31
        m.append(f'<g class="r{i}">')
        m.append(icon(66, y, colour))
        m.append(f'<rect x="90" y="{y - 3}" width="{width}" height="6" rx="3" fill="{t["faint"]}"/></g>')
    # QR finder pattern, the other way a link arrives
    q = 300
    cells = ["1111111", "1000001", "1011101", "1011101", "1011101", "1000001", "1111111"]
    for r, row in enumerate(cells):
        for col, v in enumerate(row):
            if v == "1":
                m.append(f'<rect x="{q + col * 13}" y="{128 + r * 13}" width="11" height="11" rx="2" '
                         f'fill="{t["muted"]}" opacity=".75"/>')
    m.append(f'<rect class="qr run" x="{q - 8}" y="126" width="105" height="2.5" rx="1" fill="{t["gold"]}"/>')
    return "".join(m)


def css_beforepay(t):
    out = ["@keyframes scan{0%{transform:translateX(24px);opacity:0}3%{opacity:1}24%{transform:translateX(369px);opacity:1}27%,100%{transform:translateX(369px);opacity:0}}.scan{animation:scan 9s infinite}",
           "@keyframes qr{0%,100%{transform:none}50%{transform:translateY(92px)}}.qr{animation:qr 3s ease-in-out infinite}"]
    for cls, a in (("who", 27), ("r0", 38), ("r1", 47), ("r2", 56)):
        out.append(f".{cls}{{animation:{cls} 9s infinite}}@keyframes {cls}{{0%,{a}%{{opacity:0;transform:translateY(8px)}}{a + 5}%,95%{{opacity:1;transform:none}}100%{{opacity:0}}}}")
    return "".join(out) + "\n"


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
    # three calls arrive, then both units leave, once every 4.5 s
    def pulse(x1, y1, x2, y2, start, end, r, colour):
        return (f'<circle class="run" r="{r}" fill="{colour}" opacity="0"><animateMotion dur="4.5s" repeatCount="indefinite" path="M{x1} {y1}L{x2} {y2}" '
                f'keyPoints="0;0;1;1" keyTimes="0;{start};{end};1" calcMode="linear"/><animate attributeName="opacity" dur="4.5s" repeatCount="indefinite" '
                f'calcMode="discrete" values="0;1;0" keyTimes="0;{start};{end}"/></circle>')
    for i, (x, y) in enumerate(calls):
        m.append(pulse(x, y, *hub, .02 + i * .13, .28 + i * .13, 4.5, t["ink"]))
    for x, y in units:
        m.append(pulse(*hub, x, y, .6, .86, 5, t["gold"]))
    for x, y in calls:
        for r, o in ((20, .35), (13, .6)):
            m.append(f'<circle class="ping" style="animation-delay:-{r * .07 + y * .01:.2f}s" cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{t["muted"]}" stroke-width="1.25" opacity="{o}"/>')
        m.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{t["muted"]}"/>')
    m.append(f'<circle class="ping" cx="{hub[0]}" cy="{hub[1]}" r="24" fill="none" stroke="{t["gold"]}" stroke-width="1.25" opacity=".45"/>')
    m.append(f'<circle cx="{hub[0]}" cy="{hub[1]}" r="11" fill="{t["gold"]}"/>')
    for x, y in units:
        m.append(f'<rect x="{x - 11}" y="{y - 11}" width="22" height="22" rx="6" fill="{t["bg"]}" '
                 f'stroke="{t["gold"]}" stroke-width="2"/>')
    for k, y in enumerate((204, 216)):
        d = f"M-66 {y}" + "".join(f" q 16.5 {-7 if (i + k) % 2 == 0 else 7} 33 0" for i in range(14))
        m.append(f'<g clip-path="url(#sea)"><path class="w{k}" d="{d}" fill="none" stroke="{t["faint"]}" stroke-width="1.5" stroke-linecap="round"/></g>')
    m.append('<clipPath id="sea"><rect x="0" y="190" width="396" height="40"/></clipPath>')
    return "".join(m)


def css_naga(t):
    return ("@keyframes ping{0%{transform:scale(.45);opacity:.9}100%{transform:scale(1.35);opacity:0}}.ping{transform-box:fill-box;transform-origin:center;animation:ping 2.2s ease-out infinite}"
            "@keyframes sea{to{transform:translateX(66px)}}.w0{animation:sea 5s linear infinite}.w1{animation:sea 7s linear infinite reverse}\n")


def signal(x):
    return 66 - 44 * math.sin(x * 0.036 + 0.4) - 16 * math.sin(x * 0.11 + 1.3)


def level(y):
    return f"{max(.08, min(1, 0.12 + 0.88 * (1 - (y - 6) / 120))):.2f}"


def motif_shift(t):
    """The same signal sampled at two offsets gives two different outputs."""
    f = signal
    pts = " ".join(f"{x},{f(x):.1f}" for x in range(0, 397, 4))
    m = [f'<polyline points="{pts}" fill="none" stroke="{t["muted"]}" stroke-width="1.75" opacity=".7"/>']
    rows = [(0, t["ink"], 152), (14, t["gold"], 188)]
    m.append('<clipPath id="base"><rect x="-10" y="-20" width="420" height="148"/></clipPath>')
    for offset, colour, row_y in rows:
        for k in range(10):
            x = 16 + k * 40 + offset
            y = f(x)
            if offset:  # the second grid slides along the signal; every value is recomputed on the way
                m.append(f'<g clip-path="url(#base)"><g class="g{k}"><line x1="{x}" y1="{y:.1f}" x2="{x}" y2="260" stroke="{colour}" stroke-width="1" opacity=".35"/>'
                         f'<circle cx="{x}" cy="{y:.1f}" r="4.5" fill="{t["bg"]}" stroke="{colour}" stroke-width="2"/></g></g>'
                         f'<rect class="v{k}" x="{2 + k * 40}" y="{row_y}" width="32" height="20" rx="4" fill="{colour}" opacity="{level(y)}"/>')
                continue
            m.append(f'<line x1="{x}" y1="{y:.1f}" x2="{x}" y2="128" stroke="{colour}" stroke-width="1" opacity=".35"/>')
            m.append(f'<circle cx="{x}" cy="{y:.1f}" r="4.5" fill="{t["bg"]}" stroke="{colour}" stroke-width="2"/>')
            m.append(f'<rect x="{2 + k * 40}" y="{row_y}" width="32" height="20" rx="4" '
                     f'fill="{colour}" opacity="{level(y)}"/>')
    return "".join(m)


def css_shift(t):
    out = []
    for k in range(10):
        x0 = 16 + k * 40 + 14
        move, value = [], []
        for i in range(9):   # 14 -> 0 -> 14 pixels of offset
            o = 7 + 7 * math.cos(i / 8 * 2 * math.pi)
            x = 16 + k * 40 + o
            move.append(f"{i * 12.5:g}%{{transform:translate({x - x0:.1f}px,{signal(x) - signal(x0):.1f}px)}}")
            value.append(f"{i * 12.5:g}%{{opacity:{level(signal(x))}}}")
        out.append(f"@keyframes g{k}{{{''.join(move)}}}@keyframes v{k}{{{''.join(value)}}}.g{k}{{animation:g{k} 6s linear infinite}}.v{k}{{animation:v{k} 6s linear infinite}}")
    return "".join(out) + "\n"


COVERS = {
    "marx": dict(eyebrow="1ST PLACE &#183; MISTRAL HACKATHON LONDON", award=True, words=["marx"],
                 motif=motif_marx, css=css_marx, title="Marx",
                 desc="A speech waveform with three highlighted claims, each dropping to a verdict: two confirmed, one refuted."),
    "beforepay": dict(eyebrow="TOP 5 &#183; FINTECH HACKATHON LONDON", award=True, words=["beforepay"],
                      motif=motif_beforepay, css=css_beforepay, title="BeforePay",
                      desc="A payment link with the registrable domain highlighted as who actually gets paid, above a short report and a QR code."),
    "naga": dict(eyebrow="VOICE AGENTS &#183; OPENAI REALTIME API", award=False, words=["naga"],
                 motif=motif_naga, css=css_naga, title="naga",
                 desc="Three emergency calls converge on one incident, which dispatches two response units."),
    "shift": dict(eyebrow="PAPER AND CODE &#183; PYTORCH", award=False, words=["shift1", "shift2"],
                  motif=motif_shift, css=css_shift, title="Shift invariance by design",
                  desc="One signal sampled at two offsets, producing two different rows of downsampled values."),
}


def main():
    ASSETS.mkdir(exist_ok=True)
    for name, t in THEMES.items():
        (ASSETS / f"hero-{name}.svg").write_text(hero(t))
        for key, c in COVERS.items():
            art = cover(t, c["eyebrow"], c["award"], c["words"], c["motif"](t), c["title"], c["desc"], c["css"](t))
            (ASSETS / f"cover-{key}-{name}.svg").write_text(art)
    print("wrote", len(list(ASSETS.glob("*.svg"))), "files to", ASSETS)


if __name__ == "__main__":
    main()
