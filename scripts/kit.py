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

CREAM, INK = "#eeeae1", "#0e0e11"
BLUE, BLUE_SOFT = "#3346ff", "#7d88ff"

# Nothing has a background of its own, so these sit straight on GitHub's dark and light pages.
THEMES = {
    "dark": dict(fg=CREAM, sub="#a3a5ad", dim="#7d818c", blue=BLUE_SOFT, line="#262b36"),
    "light": dict(fg=INK, sub="#55565c", dim="#7a7b80", blue=BLUE, line="#dfe0e4"),
}

# family -> file, plus a second file for letters the first one lacks. All under the SIL Open Font License.
FONTS = {"MR": ("MonaSans-Regular.woff2",), "MM": ("MonaSans-Medium.woff2", "MonaSans-Medium-ext.woff2"), "IS": ("InstrumentSerif-Italic.ttf",)}
SANS = "'Segoe UI',-apple-system,Helvetica,Arial,sans-serif"

BASE_CSS = (f".MR{{font-family:MR,{SANS}}}.MM{{font-family:MM,{SANS};font-weight:500}}.IS{{font-family:IS,Georgia,serif;font-style:italic}}"
    ".ink{animation:ink .01s linear both}@keyframes ink{from{opacity:0}to{opacity:1}}"
    ".pulse{transform-box:fill-box;transform-origin:center;animation:pulse 2.6s ease-out infinite}"
    "@keyframes pulse{0%{transform:scale(1);opacity:.6}100%{transform:scale(3);opacity:0}}"
)
STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}.pulse{opacity:0}}"

@lru_cache(maxsize=None)
def _font(file: str) -> TTFont:
    return TTFont(VENDOR / "fonts" / file)


def width(family: str, text: str, size: float, spacing: float = 0) -> float:
    total = 0.0
    for c in text:
        for file in FONTS[family]:
            font = _font(file)
            glyph = font.getBestCmap().get(ord(c))
            if glyph:
                total += font["hmtx"].metrics[glyph][0] / font["head"].unitsPerEm
                break
        else:
            raise SystemExit(f"{family} has no {c!r}")
    return total * size + spacing * len(text)


def _embed(family: str, letters: str) -> str:
    faces, left = [], set(letters) - {"\n"}
    for file in FONTS[family]:
        have = {c for c in left if ord(c) in _font(file).getBestCmap()}
        left -= have
        if not have:
            continue
        font = TTFont(VENDOR / "fonts" / file)
        options = subset.Options()
        options.layout_features = ["kern", "liga"]
        cutter = subset.Subsetter(options)
        cutter.populate(text="".join(sorted(have)))
        cutter.subset(font)
        out = io.BytesIO()
        font.flavor = "woff2"
        font.save(out)
        style = "italic" if family == "IS" else "normal"  # or browsers slant the letters a second time
        only = "" if file == FONTS[family][0] else "unicode-range:" + ",".join(f"U+{ord(c):X}" for c in sorted(have)) + ";"
        faces.append(f"@font-face{{font-family:{family};font-style:{style};font-weight:100 900;{only}"
                     f"src:url(data:font/woff2;base64,{base64.b64encode(out.getvalue()).decode()}) format('woff2')}}")
    return "".join(faces)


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


def icon(slug: str, x: float, y: float, size: float, fill: str) -> str:
    d = re.search(r'<path d="([^"]+)"', (VENDOR / "icons" / f"{slug}.svg").read_text(encoding="utf8")).group(1)
    return f'<path transform="translate({x:g} {y:g}) scale({size / 24:.4f})" d="{d}" fill="{fill}"/>'


# the part of each drawing that still reads at the size of an app icon
CROPS = {"markdock": "8 0 186 186", "sonora": "12 16 128 128", "printdock": "22 22 156 156",
         "suryacast": "4 2 192 192", "isl": "6 6 186 186", "kala": "4 4 192 192"}


def tile(slug: str, x: float, y: float, size: float) -> tuple[str, str]:
    """A project's drawing from the portfolio as a small tile, and the motion it needs."""
    raw = (VENDOR / "art" / f"{slug}.svg").read_text(encoding="utf8")
    pad = size * .1
    raw = re.sub(r"<text.*?</text>", "", raw, flags=re.S)  # far too small to read here
    raw = re.sub(r"^<svg[^>]*>", f'<svg x="{x + pad:g}" y="{y + pad:g}" width="{size - 2 * pad:g}" height="{size - 2 * pad:g}" viewBox="{CROPS[slug]}">', raw)
    used = set(re.findall(r"emb-[a-z0-9-]+", raw))
    rules = (VENDOR / "art" / "motion.css").read_text(encoding="utf8").splitlines()
    css = [r for r in rules if any(re.match(rf"\.{u}[ :]", r) for u in used)]
    names = set(re.findall(r"animation: (emb-[a-z0-9-]+)", "".join(css)))
    css += [r for r in rules if any(r.startswith(f"@keyframes {n} ") for n in names)]
    back = ('<defs><linearGradient id="t" x1="0" y1="0" x2=".5" y2="1"><stop stop-color="#1e2650"/><stop offset="1" stop-color="#0b0d18"/></linearGradient></defs>'
            f'<rect x="{x:g}" y="{y:g}" width="{size:g}" height="{size:g}" rx="{size * .24:.1f}" fill="url(#t)"/>')
    return back + raw, "".join(css)


def arrow(x: float, y: float, colour: str, size: float = 7, down: bool = False) -> str:
    """Drawn, so it looks the same on every computer. (x, y) is its bottom left corner."""
    d = f"M{size / 2} {-size - 1}V0M.5 {-size / 2 + .5}L{size / 2} 0L{size - .5} {-size / 2 + .5}" if down else f"M0 0L{size} {-size}M{size * .2:.1f} {-size}H{size}V{-size * .2:.1f}"
    return f'<path transform="translate({x:.1f} {y:.1f})" d="{d}" stroke="{colour}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>'


def rule(y: float, x0: float, x1: float, t: dict) -> str:
    return f'<path d="M{x0:g} {y:g}H{x1:g}" stroke="{t["line"]}"/>'


def signature(x: float, y: float, w: float, fill: str, start: float, seconds: float, weight: float = 1.0) -> str:
    """My signature, replayed in the real stroke order and at the real pace of the hand."""
    rec = json.loads((VENDOR / "signature.json").read_text(encoding="utf8"))
    k, out = w / rec["width"], []
    for stroke in rec["strokes"]:
        for a, b in zip(stroke, stroke[1:]):
            t = start + seconds * b[3] / rec["duration"]
            out.append(f'<path class="ink" d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}" stroke-width="{(a[2] + b[2]) / 2 * weight:.2f}" style="animation-delay:{t:.2f}s"/>')
    return f'<g transform="translate({x:g} {y:g}) scale({k:.4f})" stroke="{fill}" stroke-linecap="round">{"".join(out)}</g>'


def svg(w: float, h: float, body: str, css: str = "", title: str = "") -> str:
    fonts = ""
    for family in FONTS:
        parts = re.findall(rf'<(text|tspan)[^>]*class="{family}"[^>]*>(.*?)</\1>', body, re.S)
        parts = [p[1] for p in parts]
        letters = unescape(re.sub(r"<[^>]+>", "", "".join(parts)))
        if letters:
            fonts += _embed(family, letters)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}" fill="none" role="img">'
            f"<title>{escape(title, quote=False)}</title><style>{fonts}{BASE_CSS}{css}{STILL}</style>{body}</svg>\n")
