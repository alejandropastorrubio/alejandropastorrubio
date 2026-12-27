#!/usr/bin/env python3
"""Draws the project pictures that are not screenshots: brain/img/*.svg

    python3 tools/figures.py

volatility, shift: numbers copied from the results of each project.
quant: a simulation of the game with the exact threshold.
twotowers, caption, tennis: illustrations, not project output (their captions say so).
"""
import math
import pathlib
import random

OUT = pathlib.Path(__file__).resolve().parent.parent / "brain" / "img"
BG, LINE, INK, SOFT, GOLD, BLUE = "#0a1020", "#33415f", "#f2eee3", "#b4bed4", "#dcb65c", "#7f9ad6"
SANS = "Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"


def text(x, y, s, size=23, fill=INK, anchor="start", weight=400, font=SANS):
    return f'<text x="{x:g}" y="{y:g}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{s}</text>'


def line(x1, y1, x2, y2, c=LINE, w=2, extra=""):
    return f'<path d="M{x1:g} {y1:g}L{x2:g} {y2:g}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round" {extra}/>'


def rect(x, y, w, h, fill="none", r=0, stroke="none", sw=2, extra=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def dot(x, y, r, fill, extra=""):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}" {extra}/>'


def save(name, body, h=480):
    (OUT / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 {h}" width="640" height="{h}">{rect(0, 0, 640, h, BG)}{"".join(body)}</svg>\n')


def volatility():
    # results/bitcoin/expanding/pairs.csv, 1 day ahead, all days, QLIKE, rival minus transformer
    rows = [("HAR, tuned", -.0387, -.0808, .0033, 0), ("Linear network", -.0378, -.0683, -.0073, 1), ("LSTM network", -.0262, -.0502, -.0023, 1), ("HAR", .0235, -.0234, .0705, 0),
            ("EWMA", .0377, .0079, .0675, 0), ("GARCH", .0528, -.0086, .1142, 0), ("GARCH, scaled", .1263, .0531, .1995, 0)]
    X = lambda v: 330 + v * 1330
    b = [text(X(0) - 14, 50, "beats the transformer", 21, SOFT, "end"), text(X(0) + 14, 50, "loses to it", 21, SOFT), line(X(0), 68, X(0), 418, SOFT)]
    for i, (n, v, lo, hi, net) in enumerate(rows):
        y, c = 96 + i * 49, GOLD if net else BLUE
        b += [text(24, y + 8, n), line(X(lo), y, X(hi), y, c, 4), dot(X(v), y, 9, c)]
    b += [dot(34, 450, 8, BLUE), text(52, 458, "Simple formula", 21, SOFT), dot(236, 450, 8, GOLD), text(254, 458, "Neural network", 21, SOFT)]
    save("volatility", b)


def shift():
    # results/summary.md, H2: mean output change between lattice shifts
    rows = [("Strided convolution", .2338), ("Max pooling", .1155), ("Max, then blur", .0190), ("Average pooling", .0151), ("Blur pooling", .0084)]
    b = [text(24, 50, "How much the output changes", 26, INK, weight=600), text(24, 82, "when the picture moves a few pixels", 23, SOFT)]
    for i, (n, v) in enumerate(rows):
        y = 124 + i * 70
        w = v / .2338 * 480
        b += [text(24, y + 14, n, 22, SOFT), rect(24, y + 24, w, 22, GOLD if n == "Average pooling" else BLUE, 4), text(24 + w + 12, y + 43, f"{v:.3f}", 22, weight=600)]
    save("shift", b)


def quant():
    # exact threshold: V(n) = E[max(r + V(n-1-L), V(n-1))], rewards exponential with mean 10
    lock, rounds, mean = 15, 2000, 10
    v = [0.0] * (rounds + 1)
    for n in range(1, rounds + 1):
        t = max(0, v[n - 1] - (v[n - 1 - lock] if n > lock else 0))
        v[n] = v[n - 1] + mean * math.exp(-t / mean)
    mid = v[999] - v[999 - lock]
    rnd = random.Random(12)
    rewards, busy, taken = [rnd.expovariate(1 / mean) for _ in range(72)], 0, []
    X, Y = lambda i: 26 + i * 8.2, lambda r: 400 - min(r, 46) * 6.6
    b = []
    for i, r in enumerate(rewards):
        if i >= busy and r >= mid:
            taken.append(i)
            busy = i + 1 + lock
            b.append(rect(X(i + 1) - 1, 96, min(lock, 72 - i - 1) * 8.2, 304, "#1a2643", 4))
    for i, r in enumerate(rewards):
        won = i in taken
        b.append(rect(X(i), Y(r), 5.4, 400 - Y(r), GOLD if won else BLUE, 2, extra="" if won else 'opacity=".7"'))
        if won:
            b.append(text(X(i) + 3, Y(r) - 10, f"+{r:.0f}", 22, GOLD, "middle", 600))
    b += [line(26, Y(mid), 616, Y(mid), INK, 2, 'stroke-dasharray="2 8"'), text(616, 40, f"Take a reward only above {mid:.1f}", 23, INK, "end"), text(616, 70, "then wait 15 rounds (shaded)", 21, SOFT, "end"),
          text(26, 440, "Each bar is the reward offered in one round", 21, SOFT)]
    save("quant", b, 464)


def twotowers():
    b = []
    for x, name, sub, c in ((56, "You", "what you rated", GOLD), (404, "A series", "its genres and ratings", BLUE)):
        b += [text(x + 90, 40, name, 25, c, "middle", 600), text(x + 90, 68, sub, 20, SOFT, "middle")]
        for k, w in enumerate((180, 136, 92)):
            b.append(rect(x + 90 - w / 2, 90 + k * 46, w, 34, "#16213c", 8, c))
        b.append(line(x + 90, 228, 320 + (x - 230) * .25, 268, c, 2.5))
    rnd = random.Random(5)
    b.append(rect(56, 268, 528, 180, "#0f1729", 14, LINE))
    for _ in range(34):
        x, y = rnd.uniform(80, 560), rnd.uniform(288, 428)
        if not (x > 362 and 324 < y < 396) and math.hypot(x - 300, y - 360) > 70:  # keep the label and the circle clear
            b.append(dot(x, y, 5, BLUE, 'opacity=".45"'))
    b += [dot(300, 360, 62, "none", f'stroke="{GOLD}" stroke-width="2" stroke-dasharray="3 7"'), dot(300, 360, 10, GOLD)]
    for x, y in ((330, 335), (276, 392), (322, 388)):
        b.append(dot(x, y, 8, BLUE))
    b.append(text(376, 354, "closest series", 21) + text(376, 380, "are recommended", 21))
    save("twotowers", b, 464)


def caption():
    grass, sky = "#5f8f4e", "#a9cbe6"
    b = ['<clipPath id="p"><rect x="120" y="24" width="400" height="258" rx="12"/></clipPath><g clip-path="url(#p)">', rect(120, 24, 400, 258, sky), dot(196, 78, 26, "#f7e3a1"),
         '<path d="M120 210q110-44 210-16t190-14v110h-400z" fill="#79a862"/>', rect(120, 232, 400, 60, grass),
         # the dog, mid jump
         '<g transform="translate(316 168) rotate(-17)"><g fill="#8a5a34"><path d="M-74 2q2-28 34-28h66q24 0 26 24t-20 26h-78q-28 0-28-22z"/><path d="M-72-6q-30-10-34-38q14 18 40 22z"/>'
         '<path d="M-62 16l-34 26 7 9 44-24zM-44 20l-16 38 11 4 26-38zM26 18l30 24 8-9-24-26zM38 6l42 8 2-11-42-14z"/><path d="M38-18q0-34 30-36 22 0 26 14l22 6q4 14-16 16-10 22-34 18z"/></g>'
         '<path d="M56-50q-18 0-16 32 14 6 22-10z" fill="#5f3b20"/><circle cx="80" cy="-38" r="3.4" fill="#22150c"/><circle cx="114" cy="-32" r="4" fill="#22150c"/></g>',
         '<ellipse cx="462" cy="92" rx="31" ry="8" fill="#d8453b"/><ellipse cx="462" cy="89" rx="22" ry="4" fill="#ef7a70"/>', "</g>"]
    b += [line(320, 292, 320, 320, SOFT, 2.5), '<path d="M312 312l8 10 8-10" fill="none" stroke="#b4bed4" stroke-width="2.5" stroke-linecap="round"/>']
    words, x = ["a", "dog", "jumps", "for", "a", "red", "frisbee"], 0
    widths = [18 + 13.2 * len(w) + 12 for w in words]
    x = (640 - sum(widths) - 8 * (len(words) - 1)) / 2
    for w, wd in zip(words, widths):
        b += [rect(x, 336, wd, 46, "#16213c", 10, GOLD), text(x + wd / 2, 367, w, 23, INK, "middle")]
        x += wd + 8
    b.append(text(320, 418, "one word at a time, each chosen from the picture", 21, SOFT, "middle"))
    b.append(text(320, 444, "and the words before it", 21, SOFT, "middle"))
    save("caption", b, 464)


def tennis():
    b = [rect(24, 24, 250, 416, "#1f4e79", 8), rect(54, 56, 190, 352, "#2b6aa0", 0, INK, 3), line(78, 56, 78, 408, INK), line(220, 56, 220, 408, INK), line(78, 140, 220, 140, INK), line(78, 324, 220, 324, INK), line(149, 140, 149, 324, INK),
         line(40, 232, 258, 232, INK, 4)]
    rnd = random.Random(8)
    for _ in range(17):
        x, y = rnd.gauss(108, 16), rnd.gauss(92, 18)
        b.append(dot(min(214, max(84, x)), min(132, max(64, y)), 6, GOLD, 'opacity=".9"'))
    for _ in range(8):
        b.append(dot(rnd.uniform(140, 212), rnd.uniform(70, 210), 6, GOLD, 'opacity=".9"'))
    b.append('<path d="M196 386Q190 210 110 94" fill="none" stroke="#f2eee3" stroke-width="2.5" stroke-dasharray="3 8" stroke-linecap="round"/>')
    b += [rect(306, 40, 310, 78, "#26334f", 16), text(324, 72, "Where does her forehand", 21), text(324, 100, "land most often?", 21),
          rect(306, 138, 310, 148, "#0f1729", 16, LINE), text(324, 170, "SELECT zone, COUNT(*)", 18, BLUE, font=MONO), text(324, 197, "FROM strokes", 18, BLUE, font=MONO), text(324, 224, "WHERE type = 'forehand'", 18, BLUE, font=MONO), text(324, 251, "GROUP BY zone", 18, BLUE, font=MONO),
          rect(306, 306, 310, 78, "#3a2f14", 16, GOLD), text(324, 338, "Deep in the left corner,", 21), text(324, 366, "17 of 25 shots.", 21), dot(316, 418, 7, GOLD), text(332, 426, "Each dot is a bounce", 21, SOFT)]
    save("tennis", b, 464)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for f in (volatility, shift, quant, twotowers, caption, tennis):
        f()
    print("wrote 6 figures to", OUT)
