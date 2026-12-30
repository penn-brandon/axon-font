"""Specimen page: one self-contained HTML file with the font inlined."""

import html

PAGE = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Axon</title>
<style>
@font-face{font-family:Axon;src:url(data:font/woff2;base64,__B64__) format('woff2')}
:root{--bg:#07090c;--fg:#e9eef2;--dim:#6d7a86;--line:#1a2129;--hi:#5cf2c8}
*{box-sizing:border-box;margin:0}
body{background:var(--bg);color:var(--fg);font:20px/1.5 Axon,sans-serif;padding:64px 6vw 96px}
h1{font-size:clamp(72px,17vw,220px);font-weight:400;line-height:.95;letter-spacing:.02em}
h2{font-size:14px;font-weight:400;letter-spacing:.2em;text-transform:uppercase;color:var(--dim);
   margin:72px 0 20px;padding-top:20px;border-top:1px solid var(--line)}
.lead{color:var(--dim);font-size:24px;margin-top:20px;max-width:30em}
.lead b{color:var(--hi);font-weight:400}
.big{font-size:clamp(30px,5.2vw,64px);line-height:1.25;word-break:break-word}
.text{max-width:34em;font-size:22px}
.sizes p{white-space:nowrap;overflow:hidden}
.raw{font-variant-ligatures:none;color:var(--dim)}
.ligs{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:1px;background:var(--line);
      border:1px solid var(--line)}
.ligs div{background:var(--bg);padding:18px 12px;text-align:center}
.ligs span{display:block;font-size:44px;line-height:1.2}
.ligs small{font-size:15px}
.icons{display:grid;grid-template-columns:repeat(auto-fill,minmax(112px,1fr));gap:1px;background:var(--line);
       border:1px solid var(--line)}
.icons div{background:var(--bg);padding:20px 4px 12px;text-align:center}
.icons div:hover{color:var(--hi)}
.icons span{display:block;font-size:40px;line-height:1.2}
.icons small{font-size:13px;color:var(--dim)}
code{font:inherit;color:var(--hi);font-variant-ligatures:none}
.ui{display:flex;flex-wrap:wrap;gap:12px;font-size:20px}
.ui span{border:1px solid var(--line);border-radius:10px;padding:10px 18px}
.ui span:first-child{background:var(--hi);color:var(--bg);border-color:var(--hi)}
</style>
<h1>Axon</h1>
<p class="lead">One weight. Straight lines and one curve per corner. Text, ligatures and
__NICONS__ icons in <b>__KB__ kB</b>.</p>

<h2>Glyphs</h2>
<p class="big">ABCDEFGHIJKLMNOPQRSTUVWXYZ<br>abcdefghijklmnopqrstuvwxyz<br>0123456789
<br>.,:;!?'"()[]{}/\\|-_+=&lt;&gt;*#$%&amp;@~^`•…€°×÷±</p>

<h2>Text</h2>
<p class="text">The quick brown fox jumps over the lazy dog. Signal acquired at 04:27 — orbit
stable, all systems nominal. Façade, naïve, jalapeño, Zürich, déjà vu. Efficient offline
workflows fit little letters.</p>

<h2>Sizes</h2>
<div class="sizes">__SIZES__</div>

<h2>Interface</h2>
<p class="ui"><span>:plus: New project</span><span>:search: Search</span><span>:download: Export</span>
<span>:settings: Settings</span><span>:bell: 3</span><span>Next :arrow-right:</span></p>

<h2>Ligatures — type the characters below, get the glyph above</h2>
<div class="ligs">__LIGS__</div>

<h2>Icons — type <code>:name:</code></h2>
<div class="icons">__ICONS__</div>
</html>
"""


def specimen(b64, icon_map, letters):
    """Return the specimen page. b64 is the WOFF2 file, base64-encoded."""
    ligs = "".join(
        f"<div><span>{html.escape(s)}</span><small class=raw>{html.escape(s)}</small></div>"
        for s in list(letters.LIGATURES) + ["<3"])
    icons = "".join(f"<div><span>&#x{cp:x};</span><small>{n}</small></div>" for n, cp in icon_map.items())
    sizes = "".join(
        f'<p style="font-size:{s}px">{s} Hyperion relay online -> 12 nodes synced :check:</p>'
        for s in (12, 14, 16, 20, 28, 40))
    kb = f"{len(b64) * 3 / 4 / 1000:.1f}"
    return (PAGE.replace("__B64__", b64).replace("__LIGS__", ligs).replace("__ICONS__", icons)
            .replace("__SIZES__", sizes).replace("__NICONS__", str(len(icon_map))).replace("__KB__", kb))
