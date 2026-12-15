#!/usr/bin/env python3
"""Renders README.md through GitHub's markdown API into readme-preview.html
(light and dark, local assets) so changes can be checked before pushing.
Needs GH_TOKEN in the environment."""
import json, pathlib, subprocess
root = pathlib.Path(__file__).resolve().parent.parent
md = (root / "README.md").read_text()
body = json.dumps({"text": md, "mode": "gfm", "context": "alejandropastorrubio/alejandropastorrubio"})
html = subprocess.run(["gh", "api", "markdown", "--input", "-"], input=body, capture_output=True, text=True, check=True).stdout
html = html.replace("https://raw.githubusercontent.com/alejandropastorrubio/alejandropastorrubio/main/", "")
css = """body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif;font-size:16px;line-height:1.5}
.page{padding:24px 0 48px}
.light{background:#fff;color:#1f2328;--b:#d1d9e0;--alt:#f6f8fa;--a:#0969da}
.dark{background:#0d1117;color:#f0f6fc;--b:#3d444d;--alt:#151b23;--a:#4493f8}
.col{max-width:846px;margin:0 auto;border:1px solid var(--b);border-radius:6px;padding:24px;box-sizing:border-box}
img{max-width:100%;box-sizing:content-box}a{color:var(--a);text-decoration:none}
h2{font-size:1.5em;padding-bottom:.3em;border-bottom:1px solid var(--b);margin:24px 0 16px}
p{margin:0 0 16px}table{border-spacing:0;border-collapse:collapse;display:block;width:max-content;max-width:100%;overflow:auto;margin-bottom:16px}
td{padding:6px 13px;border:1px solid var(--b)}tr{border-top:1px solid var(--b)}tr:nth-child(2n){background:var(--alt)}
ul{padding-left:2em;margin:0 0 16px}li+li{margin-top:.25em}sub{font-size:75%}"""
light = html.replace('<source media="(prefers-color-scheme: dark)"', '<source media="(min-width: 99999px)"')
dark = html.replace('<source media="(prefers-color-scheme: dark)"', '<source media="all"')
(root / "readme-preview.html").write_text(
    f'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>readme preview</title><style>{css}</style>'
    f'<body><div class="page light"><div class="col">{light}</div></div><div class="page dark"><div class="col">{dark}</div></div>')
print("wrote readme-preview.html")
