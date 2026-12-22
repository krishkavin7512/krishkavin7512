"""Colours, fonts, the signature and small helpers shared by every picture on the profile.

Each SVG carries its own fonts and icons, because GitHub loads README images with no network access.
The look, the drawings and the recorded signature come from my portfolio.
"""
from __future__ import annotations

import base64
import io
import json
import os
import re
from functools import lru_cache
from html import escape, unescape
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(os.path.abspath(__file__)).parent.parent
VENDOR = ROOT / "vendor"

CREAM, INK, NIGHT = "#eeeae1", "#0e0e11", "#07080c"
BLUE, BLUE_SOFT = "#3346ff", "#7d88ff"

THEMES = {
    "dark": dict(bg=("#171d3d", NIGHT), panel="#0b0d14", fg=CREAM, blue=BLUE_SOFT, edge="#2c3470",
                 line="#262a35", sub="#a5a3a0", dim="#8b8f9c", block=CREAM, block_text=INK, block_edge="#c9c4b8"),
    "light": dict(bg=("#f6f3ec", "#e6e1d5"), panel="#f6f3ec", fg=INK, blue=BLUE, edge="#cfcabd",
                  line="#d8d3c7", sub="#55524c", dim="#6b675f", block="#ffffff", block_text=INK, block_edge="#d5d0c4"),
}

# family -> file. All three are under the SIL Open Font License.
FONTS = {"MS": "MonaSans-WideExtraBold.ttf", "IS": "InstrumentSerif-Italic.ttf", "GM": "GeistMono-Medium.ttf"}
STACKS = {"MS": "MS,'Arial Black',Arial,sans-serif", "IS": "IS,'Iowan Old Style',Georgia,serif",
          "GM": "GM,ui-monospace,Menlo,Consolas,monospace"}

BASE_CSS = "".join(f".{k}{{font-family:{v}}}" for k, v in STACKS.items()) + (
    ".IS{font-style:italic}"
    ".in{animation:in .7s cubic-bezier(.22,1,.36,1) both}"
    "@keyframes in{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}"
    ".ink{animation:ink .01s linear both}@keyframes ink{from{opacity:0}to{opacity:1}}"
    ".pulse{transform-box:fill-box;transform-origin:center;animation:pulse 2.4s ease-out infinite}"
    "@keyframes pulse{0%{transform:scale(1);opacity:.7}100%{transform:scale(3.2);opacity:0}}"
)
STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}.pulse{opacity:0}}"

ICONS = {  # not in simple-icons
    "mail": "M2 5.5A1.5 1.5 0 0 1 3.5 4h17A1.5 1.5 0 0 1 22 5.5v13a1.5 1.5 0 0 1-1.5 1.5h-17A1.5 1.5 0 0 1 2 18.5zm2.2.5 7.8 6.2L19.8 6zM4 8.2V18h16V8.2l-8 6.3z",
    "linkedin": "M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9.5h4V21H3zm6.5 0h3.8v1.6h.06c.53-1 1.83-2 3.77-2 4.03 0 4.77 2.65 4.77 6.1V21h-4v-5.1c0-1.22-.02-2.8-1.7-2.8-1.71 0-1.97 1.33-1.97 2.7V21h-4z",
}


@lru_cache(maxsize=None)
def _font(family: str) -> TTFont:
    return TTFont(VENDOR / "fonts" / FONTS[family])


def width(family: str, text: str, size: float, spacing: float = 0) -> float:
    font = _font(family)
    cmap, hmtx = font.getBestCmap(), font["hmtx"].metrics
    units = sum(hmtx[cmap[ord(c)]][0] if ord(c) in cmap else 500 for c in text)
    return units * size / font["head"].unitsPerEm + spacing * len(text)


def _embed(family: str, text: str) -> str:
    font = TTFont(VENDOR / "fonts" / FONTS[family])
    options = subset.Options()
    options.flavor = "woff2"
    options.layout_features = ["kern", "liga"]
    cutter = subset.Subsetter(options)
    cutter.populate(text=text)
    cutter.subset(font)
    out = io.BytesIO()
    font.flavor = "woff2"
    font.save(out)
    # name the real style and weight, or browsers slant and thicken the letters a second time
    style = "italic" if family == "IS" else "normal"
    return (f"@font-face{{font-family:{family};font-style:{style};font-weight:100 900;src:url(data:font/woff2;base64,"
            f"{base64.b64encode(out.getvalue()).decode()}) format('woff2')}}")


def text(family: str, x: float, y: float, size: float, fill: str, s: str, anchor: str = "", spacing: float = 0, extra: str = "") -> str:
    a = f' text-anchor="{anchor}"' if anchor else ""
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return f'<text class="{family}" x="{x:g}" y="{y:g}" font-size="{size:g}" fill="{fill}"{a}{ls}{extra}>{escape(s, quote=False)}</text>'


def wrap(family: str, s: str, size: float, limit: float) -> list[str]:
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if cur and width(family, trial, size) > limit:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]


def balance(family: str, s: str, size: float, limit: float) -> list[str]:
    """Wrap into lines of similar length, so no single word is left hanging."""
    lines = wrap(family, s, size, limit)
    while limit > 20 and len(wrap(family, s, size, limit - 4)) == len(lines):
        limit -= 4
    return wrap(family, s, size, limit)


def icon(slug: str, x: float, y: float, size: float, fill: str) -> str:
    d = ICONS.get(slug)
    if d is None:
        d = re.search(r'<path d="([^"]+)"', (VENDOR / "icons" / f"{slug}.svg").read_text(encoding="utf8")).group(1)
    return f'<path transform="translate({x:g} {y:g}) scale({size / 24:.4f})" d="{d}" fill="{fill}"/>'


def art(slug: str, x: float, y: float, height: float) -> tuple[str, str, float]:
    """A drawing from the portfolio: its markup, the motion it needs, and how wide it is."""
    raw = (VENDOR / "art" / f"{slug}.svg").read_text(encoding="utf8")
    w, h = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', raw).groups())
    raw = re.sub(r'^<svg[^>]*viewBox="([^"]+)"[^>]*>', rf'<svg x="{x:g}" y="{y:g}" width="{height * w / h:g}" height="{height:g}" viewBox="\1">', raw)
    used = set(re.findall(r"emb-[a-z0-9-]+", raw))
    rules = (VENDOR / "art" / "motion.css").read_text(encoding="utf8").splitlines()
    css = [r for r in rules if any(re.match(rf"\.{u}[ :]", r) for u in used)]
    names = set(re.findall(r"animation: (emb-[a-z0-9-]+)", "".join(css)))
    css += [r for r in rules if any(r.startswith(f"@keyframes {n} ") for n in names)]
    return raw, "".join(css), height * w / h


def signature(x: float, y: float, w: float, fill: str, start: float, seconds: float, weight: float = 1.0) -> str:
    """My signature, replayed in the real stroke order and at the real pace of the hand."""
    rec = json.loads((VENDOR / "signature.json").read_text(encoding="utf8"))
    k, out = w / rec["width"], []
    for stroke in rec["strokes"]:
        for a, b in zip(stroke, stroke[1:]):
            t = start + seconds * b[3] / rec["duration"]
            out.append(f'<path class="ink" d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}" stroke-width="{(a[2] + b[2]) / 2 * weight:.2f}" style="animation-delay:{t:.2f}s"/>')
    return f'<g transform="translate({x:g} {y:g}) scale({k:.4f})" stroke="{fill}" stroke-linecap="round">{"".join(out)}</g>'


def halftone(x0: float, y0: float, w: float, h: float, cx: float, cy: float, reach: float, fill: str, opacity: float, step: float = 11) -> str:
    dots = []
    for r in range(int(h / step) + 1):
        for c in range(int(w / step) + 1):
            x, y = x0 + c * step + (step / 2 if r % 2 else 0), y0 + r * step
            size = 3.1 * (1 - (((x - cx) / reach) ** 2 + ((y - cy) / (reach * 0.62)) ** 2) ** 0.5)
            if size > 0.35 and x < x0 + w:
                dots.append(f"M{x - size:.1f} {y:.1f}a{size:.1f} {size:.1f} 0 1 0 {2 * size:.1f} 0a{size:.1f} {size:.1f} 0 1 0 {-2 * size:.1f} 0z")
    return f'<path d="{"".join(dots)}" fill="{fill}" opacity="{opacity}"/>'


def panel(w: float, h: float, t: dict, r: float = 18) -> str:
    return (f'<defs><linearGradient id="bg" x1="0" y1="0" x2=".55" y2="1"><stop stop-color="{t["bg"][0]}"/><stop offset=".75" stop-color="{t["bg"][1]}"/></linearGradient></defs>'
            f'<rect x=".5" y=".5" width="{w - 1:g}" height="{h - 1:g}" rx="{r}" fill="url(#bg)" stroke="{t["edge"]}"/>')


def svg(w: float, h: float, body: str, css: str = "", title: str = "") -> str:
    fonts = ""
    for family in FONTS:
        parts = re.findall(rf'<(text|tspan)[^>]*(?:class="{family}[" ]|font-family="{family}")[^>]*>(.*?)</\1>', body, re.S)
        parts = [p[1] for p in parts]
        letters = unescape(re.sub(r"<[^>]+>", "", "".join(parts)))
        if letters:
            fonts += _embed(family, letters)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}" fill="none" role="img">'
            f"<title>{escape(title, quote=False)}</title><style>{fonts}{BASE_CSS}{css}{STILL}</style>{body}</svg>\n")
