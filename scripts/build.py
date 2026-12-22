#!/usr/bin/env python3
"""Draws the profile page: every picture in assets/ and README.md itself.

    pip install fonttools brotli
    python scripts/build.py

To change a project, a tool or a line of text, edit the lists below and run it again.
The numbers panel is drawn separately, every night, by scripts/stats.py.
"""
from __future__ import annotations

from kit import BLUE, BLUE_SOFT, CREAM, NIGHT, ROOT, THEMES, art, balance, halftone, icon, panel, signature, svg, text, width, wrap

OUT = ROOT / "assets"
SITE = "https://kavin-dev-portfolio.vercel.app"
GITHUB = "https://github.com/krishkavin7512"
RAW = "https://raw.githubusercontent.com/krishkavin7512/krishkavin7512/output"
PHONE = "(max-width: 820px)"

ROLE = "Machine Learning & Full-Stack Engineer"
LINE = "I build intelligent software, end to end."
TOTAL_PROJECTS = 16

PROJECTS = [
    dict(id="markdock", name="MarkDock", page="markdock", stat="48 pages", label="sorted into 12 scripts in testing",
         line="Teachers scan hand-marked papers and the marks sheet fills itself in.", tags="Electron · React · TypeScript",
         links=[("Live site", "https://krishkavin7512.github.io/MarkDock/"), ("Code", f"{GITHUB}/MarkDock")]),
    dict(id="sonora", name="Sonora", page="sonora", stat="~3 s", label="from picking a song to hearing it",
         line="A Discord music bot that plays the song, not the music video.", tags="Node.js · discord.js · FFmpeg",
         links=[("Live site", "https://sonora-bot.vercel.app"), ("Code", f"{GITHUB}/Sonora")]),
    dict(id="printdock", name="PrintDock", page="printdock", stat="5 → 1", label="Canon programs replaced by one app",
         line="One Windows app to print, scan and look after a Canon home printer.", tags="Electron · React · IPP · eSCL",
         links=[("Download", f"{GITHUB}/PrintDock/releases/latest"), ("Code", f"{GITHUB}/PrintDock")]),
    dict(id="suryacast", name="SuryaCast", page="suryacast", stat="48%", label="less error than a standard formula",
         line="Forecasts the solar electricity any Indian rooftop will make this week.", tags="TypeScript · React · Python", team="Team of 4",
         links=[("Live site", "https://suryacast.vercel.app"), ("Code", f"{GITHUB}/SuryaCast")]),
    dict(id="isl", name="ISL Recognition", short="ISL", page="isl-recognition", stat="92.2%", label="validation accuracy on 296 signs",
         line="Real-time Indian Sign Language recognition in the browser.", tags="TensorFlow · MediaPipe · FastAPI",
         links=[("Code", f"{GITHUB}/ISL-Recognition")]),
    dict(id="kala", name="KALĀ", page="kala", stat="5,000 yrs", label="of Indian art, in three journeys",
         line="An imagination playground, made to push the limits of my animation.", tags="JavaScript · GSAP · D3", team="Team of 4",
         links=[("Live site", "https://kala-indianart.vercel.app"), ("Code", f"{GITHUB}/Kala-Indian-Art")]),
]

STACK = [  # the first tool is the base of its stack
    ("Machine Learning", [("TensorFlow", "tensorflow"), ("scikit-learn", "scikitlearn"), ("MediaPipe", "mediapipe")]),
    ("Backend", [("Python", "python"), ("FastAPI", "fastapi"), ("Node.js", "nodedotjs")]),
    ("Frontend", [("TypeScript", "typescript"), ("React", "react"), ("Next.js", "nextdotjs"), ("GSAP", "gsap")]),
    ("Mobile & Desktop", [("Flutter", "flutter"), ("Electron", "electron")]),
    ("Data & Infra", [("Supabase", "supabase"), ("MongoDB", "mongodb"), ("Docker", "docker")]),
]

CONTACT = [
    ("portfolio", "Portfolio", None, SITE),
    ("linkedin", "LinkedIn", "linkedin", "https://www.linkedin.com/in/kavin-krish-vijayakumar-029526277/"),
    ("email", "Email", "mail", "mailto:krishkavin7512@gmail.com"),
]


def hero(t: dict, phone: bool) -> str:
    dark = t is THEMES["dark"]
    title = f"Kavin Krish Vijay. {ROLE}. {LINE} Chennai. Open to internships 2027."
    status = "OPEN TO INTERNSHIPS · 2027"
    if phone:
        w, h = 400, 500
        body = [panel(w, h, t), halftone(0, 210, w, 190, 200, 300, 210, t["blue"], .3 if dark else .22),
                text("MS", 24, 128, 66, t["fg"], "KAVIN", extra=' style="animation-delay:.05s"').replace('class="MS"', 'class="MS in"'),
                text("IS", 24, 194, 68, t["blue"], "Krish Vijay", extra=' style="animation-delay:.15s"').replace('class="IS"', 'class="IS in"'),
                signature(74, 236, 252, t["fg"], .7, 2.3, 1.5)]
        y = 412
        for i, line in enumerate(balance("MS", ROLE, 17, w - 48)):
            body.append(text("MS", 24, y + i * 23, 17, t["fg"], line))
        body.append(text("IS", 24, 472, 21, t["sub"], LINE))
        top, right = 40, w - 24
    else:
        w, h = 846, 384
        body = [panel(w, h, t), halftone(440, 0, w - 440, h, 664, 178, 250, t["blue"], .3 if dark else .22),
                text("MS", 34, 162, 98, t["fg"], "KAVIN", extra=' style="animation-delay:.05s"').replace('class="MS"', 'class="MS in"'),
                text("IS", 34, 250, 92, t["blue"], "Krish Vijay", extra=' style="animation-delay:.15s"').replace('class="IS"', 'class="IS in"'),
                signature(522, 112, 284, t["fg"], .7, 2.3, 1.4),
                f'<path d="M36 300H{w - 36}" stroke="{t["line"]}"/>',
                text("MS", 36, 340, 17.5, t["fg"], ROLE),
                text("IS", w - 36, 341, 23, t["sub"], LINE, "end")]
        top, right = 46, w - 36
    left = w - right
    dot = right - width("GM", status, 11, 1.4) - 12
    body += [text("GM", left, top, 11, t["dim"], "CHENNAI, IN", spacing=1.4), text("GM", right, top, 11, t["dim"], status, "end", 1.4),
             f'<circle class="pulse" cx="{dot:.1f}" cy="{top - 4}" r="4" fill="{t["blue"]}"/><circle cx="{dot:.1f}" cy="{top - 4}" r="4" fill="{t["blue"]}"/>']
    return svg(w, h, "".join(body), title=title)


def card(p: dict, t: dict) -> str:
    w, h, top = 415, 326, 178  # plus a little air underneath, for phones where cards stack
    picture, motion, pw = art(p["id"], 24, 20, 138)
    if pw > 180:  # the wide drawings
        picture, motion, pw = art(p["id"], 24, 26, 126)
    b = [f'<defs><linearGradient id="w" x1="0" y1="0" x2=".4" y2="1"><stop stop-color="#1b2246"/><stop offset="1" stop-color="{NIGHT}"/></linearGradient>'
         f'<clipPath id="c"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="17"/></clipPath></defs>',
         f'<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{t["panel"]}"/><rect width="{w}" height="{top}" fill="url(#w)"/>{picture}</g>',
         f'<path d="M0 {top}H{w}" stroke="{BLUE_SOFT}" stroke-opacity=".3"/>',
         f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="17.25" stroke="{t["edge"]}" stroke-width="1.5"/>']
    size = min(38, 38 * 180 / width("MS", p["stat"], 38))
    lines = balance("GM", p["label"], 11, 178)
    y = 98 - (len(lines) - 1) * 7
    b.append(text("MS", w - 24, y, size, CREAM, p["stat"], "end"))
    b += [text("GM", w - 24, y + 26 + i * 16, 11, "#a9acb8", s, "end") for i, s in enumerate(lines)]
    b.append(text("MS", 24, top + 40, 23, t["fg"], p["name"]))
    if p.get("team"):
        b.append(text("GM", w - 24, top + 38, 11, t["dim"], p["team"], "end"))
    b += [text("IS", 24, top + 68 + i * 23, 20, t["sub"], s) for i, s in enumerate(wrap("IS", p["line"], 20, w - 48))]
    b.append(text("GM", 24, h - 20, 11, t["blue"], p["tags"]))
    return svg(w, h + 10, "".join(b), motion, f'{p["name"]}: {p["line"]}')


def header(first: str, second: str, t: dict) -> str:
    # GitHub's own page colour sits behind these, so use plain ink and cream
    w = width("MS", first, 34) + 10 + width("IS", second, 42) + 8
    words = f'<text y="36"><tspan class="MS" font-size="34" fill="{t["fg"]}">{first}</tspan><tspan class="IS" dx="10" font-size="42" fill="{t["blue"]}">{second}</tspan></text>'
    return svg(round(w), 48, words, title=f"{first.capitalize()} {second}")


def block(x: float, y: float, w: float, h: float, name: str, slug: str, base: bool, t: dict) -> str:
    fill, ink = (BLUE, "#ffffff") if base else (t["block"], t["block_text"])
    edge = "#1b25b5" if base else t["block_edge"]
    return (f'<rect x="{x:g}" y="{y + 2.5:g}" width="{w:g}" height="{h:g}" rx="9" fill="{edge}"/><rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="9" fill="{fill}"/>'
            f'{icon(slug, x + 13, y + h / 2 - 8, 16, ink)}' + text("GM", x + 39, y + h / 2 + 4.5, 12.5, ink, name))


def label_for(p: dict, label: str) -> str:
    return f"{p.get('short', p['name'])} {label.lower()}"


def tools_text() -> str:
    return ". ".join(area + ": " + ", ".join(name for name, _ in tools) for area, tools in STACK)


def stack(t: dict, phone: bool) -> str:
    b = []
    if phone:
        w, y = 400, 24
        for title, tools in STACK:
            b.append(text("GM", 24, y + 12, 12, t["dim"], title))
            y += 26
            x = 24.0
            for i, (name, slug) in enumerate(tools):
                bw = 39 + width("GM", name, 12.5) + 14
                if x + bw > w - 22:
                    x, y = 24.0, y + 46
                b.append(block(round(x, 1), y, round(bw, 1), 38, name, slug, i == 0, t))
                x += bw + 8
            y += 62
        h = y - 4
    else:
        w, h, gap, pad = 846, 288, 14, 30
        cw, bh = (w - 2 * pad - 4 * gap) / 5, 40
        for c, (title, tools) in enumerate(STACK):
            x = pad + c * (cw + gap)
            for i, (name, slug) in enumerate(tools):
                b.append(block(round(x, 1), 176 - i * (bh + 7), round(cw, 1), bh, name, slug, i == 0, t))
            b.append(f'<path d="M{x:.1f} 236H{x + cw:.1f}" stroke="{t["line"]}"/>')
            b.append(text("GM", round(x, 1), 260, 12, t["dim"], title))
    return svg(w, h, panel(w, h, t) + "".join(b), title="Main tools. " + tools_text())


def button(label: str, slug: str | None, main: bool, t: dict) -> str:
    h, x = 46, 24 + (26 if slug else 0)
    w = round(x + width("GM", label, 14) + (46 if main else 24))
    fg = "#ffffff" if main else t["fg"]
    b = [f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="{h / 2 - .75}" ' + (f'fill="{BLUE}"/>' if main else f'stroke="{t["dim"]}" stroke-width="1.5"/>'),
         text("GM", x, 28, 14, fg, label)]
    if slug:
        b.append(icon(slug, 22, 15, 16, fg))
    if main:
        b.append(f'<path d="M{w - 34} 28L{w - 25} 19M{w - 32} 19H{w - 25}V26" stroke="{fg}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>')
    return svg(w, h, "".join(b), title=label)


def link(label: str, w: float, t: dict) -> str:
    """The small button under a card. The arrow is drawn, so it looks the same everywhere."""
    h, size = 40, 12 if w > 160 else 10.5
    tw = width("GM", label, size)
    x = (w - tw - 15) / 2
    b = [f'<rect x=".75" y=".75" width="{w - 1.5:g}" height="{h - 1.5}" rx="11" stroke="{t["edge"]}" stroke-width="1.5"/>',
         text("GM", round(x, 1), 24.2, size, t["fg"], label),
         f'<path transform="translate({x + tw + 7:.1f} 15.5)" d="M0 8L7.5 .5M1.5 .5H7.5V6.5" stroke="{t["blue"]}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>']
    return svg(w, h + 6, "".join(b), title=label)  # the 6 keeps rows apart when they wrap


def picture(name: str, alt: str, size: str, phone: bool = False, base: str = "./assets") -> str:
    out = ["<picture>"]
    if phone:
        out += [f'<source media="{PHONE} and (prefers-color-scheme: dark)" srcset="{base}/{name}-phone-dark.svg">',
                f'<source media="{PHONE}" srcset="{base}/{name}-phone-light.svg">']
    out += [f'<source media="(prefers-color-scheme: dark)" srcset="{base}/{name}-dark.svg">', f'<img src="{base}/{name}-light.svg" {size} alt="{alt}">', "</picture>"]
    return "".join(out)


def readme() -> str:
    full, small, h46, h48 = 'width="100%"', 'width="415"', 'height="46"', 'height="48"'
    intro = f"Kavin Krish Vijay. {ROLE.replace('&', 'and')}. {LINE} Chennai. Open to internships 2027."

    def title(slug: str, words: str) -> list[str]:
        return ["<p><br>" + picture("h-" + slug, words, h48) + "</p>", ""]

    def linked(p: dict) -> str:
        alt = f"{p['name']}: {p['line']} {p['stat']} {p['label']}."
        return f'<a href="{SITE}/work/{p["page"]}">' + picture("card-" + p["id"], alt, small) + "</a>"

    def links(p: dict) -> list[str]:
        # no width here: each picture's own size makes the row line up on both computers and phones
        return [f'<a href="{url}">' + picture(f"l-{p['id']}-{i}", label_for(p, label), 'height="46"', True) + "</a>" for i, (label, url) in enumerate(p["links"])]

    out = ["<!-- Drawn by scripts/build.py. Edit the lists there, not this file. The numbers panel is redrawn nightly by .github/workflows/profile.yml -->", "",
           '<p align="center">' + picture("hero", intro, full, True) + "</p>", ""] + title("work", "Selected work")
    for a, b in zip(PROJECTS[::2], PROJECTS[1::2]):
        out += ['<p align="center">', linked(a), linked(b), "<br>", *links(a), *links(b), "</p>", ""]
    out += [f'<p align="center"><a href="{SITE}/work">' + picture("b-all", f"See all {TOTAL_PROJECTS} projects", h46) + "</a></p>", ""]
    out += title("tools", "Main tools") + ['<p align="center">' + picture("stack", tools_text(), full, True) + "</p>", ""]
    out += title("numbers", "In numbers") + ['<p align="center">' + picture("stats", "Contributions over the last year, week by week, and the languages used most.", full, True, RAW) + "</p>", ""]
    out += title("hello", "Say hello") + ["<p>"] + [f'<a href="{url}">' + picture("b-" + slug, label, h46) + "</a>" for slug, label, _, url in CONTACT] + ["</p>", ""]
    return "\n".join(out)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    files = {}
    for name, t in THEMES.items():
        for phone in (False, True):
            tag = f"-phone-{name}" if phone else f"-{name}"
            files["hero" + tag] = hero(t, phone)
            files["stack" + tag] = stack(t, phone)
        for p in PROJECTS:
            files[f'card-{p["id"]}-{name}'] = card(p, t)
            alone = len(p["links"]) == 1
            for i, (label, _) in enumerate(p["links"]):
                files[f'l-{p["id"]}-{i}-{name}'] = link(label_for(p, label), 414 if alone else 205, t)
                files[f'l-{p["id"]}-{i}-phone-{name}'] = link(label_for(p, label).replace(" site", ""), 304 if alone else 150, t)
        for slug, first, second in (("work", "SELECTED", "work"), ("tools", "MAIN", "tools"), ("numbers", "IN", "numbers"), ("hello", "SAY", "hello")):
            files[f"h-{slug}-{name}"] = header(first, second, t)
        files[f"b-all-{name}"] = button(f"See all {TOTAL_PROJECTS} projects", None, True, t)
        for i, (slug, label, ic, _) in enumerate(CONTACT):
            files[f"b-{slug}-{name}"] = button(label, ic, i == 0, t)
    for old in OUT.glob("*.svg"):
        if old.stem not in files:
            old.unlink()
    for stem, body in files.items():
        (OUT / f"{stem}.svg").write_text(body, encoding="utf8", newline="\n")
    (ROOT / "README.md").write_text(readme(), encoding="utf8", newline="\n")
    print(f"{len(files)} pictures, {sum(map(len, files.values())) // 1024} KB, and README.md")


if __name__ == "__main__":
    main()
