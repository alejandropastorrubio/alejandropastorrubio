#!/usr/bin/env python3
"""Outlines extra display names without macOS: Bitstream Charter through freetype-py.

    python3 tools/outline_ft.py /usr/share/fonts/X11/Type1/c0648bt_.pfb

Same format as outlines.json, written to tools/outlines_brain.json."""
import json, pathlib, sys
import freetype

NAMES = {"n_marx": "Marx", "n_naga": "naga", "n_tieout": "tieout", "n_beforepay": "BeforePay", "n_shift": "Shift invariance"}
SIZE = 46
face = freetype.Face(sys.argv[1])
face.set_char_size(1000 * 64, 0, 72, 72)
k = SIZE / 1000 / 64
out = {}
for key, text in NAMES.items():
    d, x, prev = [], 0, None
    for ch in text:
        i = face.get_char_index(ch)
        if prev:
            x += face.get_kerning(prev, i).x
        face.load_glyph(i, freetype.FT_LOAD_NO_BITMAP | freetype.FT_LOAD_NO_HINTING)
        p = lambda v: f"{(v.x + x) * k:.1f} {-v.y * k:.1f}"
        seg = []
        face.glyph.outline.decompose(seg, move_to=lambda a, c: c.append(("Z" if c else "") + "M" + p(a)), line_to=lambda a, c: c.append("L" + p(a)),
                                     conic_to=lambda a, b, c: c.append("Q" + p(a) + " " + p(b)), cubic_to=lambda a, b, e, c: c.append("C" + p(a) + " " + p(b) + " " + p(e)))
        d += seg + ["Z"] if seg else []
        x += face.glyph.linearHoriAdvance / 65536 * 64
        prev = i
    out[key] = {"d": "".join(d), "w": round(x * k, 1)}
pathlib.Path(__file__).with_name("outlines_brain.json").write_text(json.dumps(out))
print({a: b["w"] for a, b in out.items()})
