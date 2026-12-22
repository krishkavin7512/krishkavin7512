#!/usr/bin/env python3
"""Draws the profile page: every picture in assets/ and README.md itself.

    pip install fonttools brotli
    python scripts/build.py

To change a project, a tool or a line of text, edit the lists below and run it again.
The numbers panel is drawn separately, every night, by scripts/stats.py.
"""
from __future__ import annotations

from kit import ROOT, THEMES, arrow, icon, rule, signature, svg, text, tile, width, wrap

OUT = ROOT / "assets"
SITE = "https://kavin-dev-portfolio.vercel.app"
GITHUB = "https://github.com/krishkavin7512"
RAW = "https://raw.githubusercontent.com/krishkavin7512/krishkavin7512/output"
PHONE = "(max-width: 820px)"

ROLE = "Machine Learning & Full-Stack Engineer"
LINE = "I build intelligent software, end to end."
TOTAL_PROJECTS = 16

PROJECTS = [  # fact: the bold part, then the rest
    dict(id="markdock", name="MarkDock", page="markdock", fact=("48 pages", "sorted into 12 scripts in testing"),
         line="Teachers scan hand-marked papers and the marks sheet fills itself in.",
         live="https://krishkavin7512.github.io/MarkDock/", code=f"{GITHUB}/MarkDock"),
    dict(id="sonora", name="Sonora", page="sonora", fact=("About 3 s", "from pick to play"),
         line="A Discord music bot that plays the song, not the music video.",
         live="https://sonora-bot.vercel.app", code=f"{GITHUB}/Sonora"),
    dict(id="printdock", name="PrintDock", page="printdock", fact=("5 Canon programs", "replaced by 1"),
         line="One Windows app to print, scan and look after a Canon home printer.",
         download=f"{GITHUB}/PrintDock/releases/latest", code=f"{GITHUB}/PrintDock"),
    dict(id="suryacast", name="SuryaCast", page="suryacast", fact=("48%", "less error than a standard formula"), team="Team of 4",
         line="Forecasts the solar electricity any Indian rooftop will make this week.",
         live="https://suryacast.vercel.app", code=f"{GITHUB}/SuryaCast"),
    dict(id="isl", name="ISL Recognition", page="isl-recognition", fact=("92.2%", "validation accuracy, 296 signs"),
         line="Real-time Indian Sign Language recognition in the browser.", code=f"{GITHUB}/ISL-Recognition"),
    dict(id="kala", name="KALĀ", page="kala", fact=("5,000 years", "of Indian art"), team="Team of 4",
         line="An imagination playground, made to push the limits of my animation.",
         live="https://kala-indianart.vercel.app", code=f"{GITHUB}/Kala-Indian-Art"),
]

STACK = [
    ("Machine Learning", [("TensorFlow", "tensorflow"), ("scikit-learn", "scikitlearn"), ("MediaPipe", "mediapipe")]),
    ("Backend", [("Python", "python"), ("FastAPI", "fastapi"), ("Node.js", "nodedotjs")]),
    ("Frontend", [("TypeScript", "typescript"), ("React", "react"), ("Next.js", "nextdotjs"), ("GSAP", "gsap")]),
    ("Mobile & Desktop", [("Flutter", "flutter"), ("Electron", "electron")]),
    ("Data & Infra", [("Supabase", "supabase"), ("MongoDB", "mongodb"), ("Docker", "docker")]),
]

CONTACT = [("Portfolio", SITE), ("LinkedIn", "https://www.linkedin.com/in/kavin-krish-vijayakumar-029526277/"), ("Email", "mailto:krishkavin7512@gmail.com")]

# The page is 846 px wide on a computer and about 308 px on a phone, and everything is drawn at those sizes.
WIDE, NARROW = 846, 308


def hero(t: dict, phone: bool) -> str:
    status = "Open to internships 2027"
    w = NARROW if phone else WIDE
    small, name, serif, gap = (12, 37, 42, 8) if phone else (13.5, 62, 70, 14)
    dot = w - width("MR", status, small) - 11
    b = [text("MR", 0, 14, small, t["sub"], "Chennai, India"), text("MR", w, 14, small, t["sub"], status, "end"),
         f'<circle class="pulse" cx="{dot:.1f}" cy="9.6" r="3" fill="{t["blue"]}"/><circle cx="{dot:.1f}" cy="9.6" r="3" fill="{t["blue"]}"/>', rule(30.5, 0, w, t)]
    y = 88 if phone else 122
    b.append(f'<text y="{y}"><tspan class="MM" font-size="{name}" letter-spacing="{-.035 * name:.2f}" fill="{t["fg"]}">Kavin</tspan>'
             f'<tspan class="IS" dx="{gap}" font-size="{serif}" letter-spacing="{-.01 * serif:.2f}" fill="{t["blue"]}">Krish Vijay</tspan></text>')
    if phone:
        b += [text("MM", 0, 122, 14.5, t["fg"], ROLE), text("MR", 0, 144, 13.5, t["sub"], LINE), signature(56, 172, 196, t["fg"], .5, 2.3, 1.15), rule(283.5, 0, w, t)]
        h = 284
    else:
        b += [text("MM", 1, 166, 17, t["fg"], ROLE), text("MR", 1, 191, 15.5, t["sub"], LINE), signature(606, 62, 236, t["fg"], .5, 2.3, 1.05), rule(219.5, 0, w, t)]
        h = 220
    return svg(w, h, "".join(b), title=f"Kavin Krish Vijay. {ROLE}. {LINE} Chennai. {status}.")


def title(first: str, second: str, t: dict) -> str:
    w = width("MM", first, 21) + 6 + width("IS", second, 25) + 4
    words = f'<text y="24"><tspan class="MM" font-size="21" letter-spacing="-.4" fill="{t["fg"]}">{first}</tspan><tspan class="IS" dx="6" font-size="25" fill="{t["blue"]}">{second}</tspan></text>'
    return svg(round(w), 34, words, title=f"{first} {second}")


# A project is one line of the list, cut into pictures because each needs its own link: the project, then live, then code.
LINK = .12


def project(p: dict, t: dict, phone: bool, first: bool) -> str:
    page = NARROW if phone else WIDE
    w = round(page * (1 - LINK * (2 if "live" in p or "download" in p else 1)), 2)
    right = page * (1 - 2 * LINK)
    if phone:
        h, size, x = 98, 42, 56
        picture_, motion = tile(p["id"], 0, 17, size)
        b = [text("MM", x, 30, 15.5, t["fg"], p["name"])]
        if p.get("team"):
            b.append(text("MR", x + width("MM", p["name"], 15.5) + 8, 30, 11, t["dim"], p["team"]))
        b += [text("MR", x, 49 + i * 16, 12, t["sub"], s) for i, s in enumerate(wrap("MR", p["line"], 12, right - x - 4))]
    else:
        h, size, x = 84, 52, 72
        picture_, motion = tile(p["id"], 0, 16, size)
        big, rest = p["fact"]
        b = [text("MM", x, 38, 17, t["fg"], p["name"]), text("MR", x, 60, 14, t["sub"], p["line"])]
        if p.get("team"):
            b.append(text("MR", round(x + width("MM", p["name"], 17) + 10, 1), 38, 12.5, t["dim"], p["team"]))
        b.append(f'<text x="{right - 14:.1f}" y="38" font-size="13" text-anchor="end"><tspan class="MM" fill="{t["fg"]}">{big}</tspan><tspan class="MR" dx="4" fill="{t["dim"]}">{rest}</tspan></text>')
    lines = rule(h - .5, 0, w, t) + (rule(.5, 0, w, t) if first else "")
    return svg(w, h, lines + picture_ + "".join(b), motion, f'{p["name"]}: {p["line"]}')


def link(kind: str, t: dict, phone: bool, first: bool) -> str:
    w, h = round((NARROW if phone else WIDE) * LINK, 2), 98 if phone else 84
    b = [rule(h - .5, 0, w, t)] + ([rule(.5, 0, w, t)] if first else [])
    if phone:  # there is only room for a sign: an arrow out, an arrow down, or code brackets
        cx, cy = w / 2 + 4, 38
        if kind == "code":
            b.append(f'<path transform="translate({cx:.1f} {cy})" d="M-4 -5L-9 0L-4 5M4 -5L9 0L4 5" stroke="{t["fg"]}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>')
        else:
            b.append(arrow(cx - 5, cy + 5, t["fg"], 10, kind == "download"))
    else:
        label = kind.capitalize()
        tw = width("MR", label, 13.5)
        end = w - (0 if kind == "code" else 16)
        b += [text("MR", round(end - tw - 13, 1), 48, 13.5, t["fg"], label), arrow(end - 8, 47, t["blue"], 7, kind == "download")]
    return svg(w, h, "".join(b), title=kind)


def more(label: str, t: dict, size: float = 14.5, pad: float = 0) -> str:
    """A plain text link with a thin line under it."""
    tw = width("MM", label, size)
    return svg(round(tw + 15 + pad), 30, text("MM", 0, 18, size, t["fg"], label) + arrow(tw + 6, 17, t["blue"], 7) + rule(26.5, 0, tw + 14, dict(line=t["dim"])), title=label)


def tools_text() -> str:
    return ". ".join(area + ": " + ", ".join(name for name, _ in tools) for area, tools in STACK)


def stack(t: dict, phone: bool) -> str:
    cols, w, gap, step = (2, NARROW, 20, 26) if phone else (5, WIDE, 26, 28)
    cw, y, b = (w - (cols - 1) * gap) / cols, 0, []
    for r in range(0, len(STACK), cols):
        row = STACK[r:r + cols]
        for c, (area, tools) in enumerate(row):
            x = round(c * (cw + gap), 1)
            b += [text("MR", x, y + 14, 12.5, t["dim"], area), rule(y + 25.5, x, x + cw, t)]
            for i, (name, slug) in enumerate(tools):
                b += [icon(slug, x, y + 39 + i * step, 15, t["sub"]), text("MR", x + 25, y + 51.5 + i * step, 14.5, t["fg"], name)]
        y += 34 + step * max(len(tools) for _, tools in row) + (22 if phone else 0)
    return svg(w, y + (0 if phone else 6), "".join(b), title="Main tools. " + tools_text())


def picture(name: str, alt: str, size: str = "", phone: bool = False, base: str = "./assets") -> str:
    out = ["<picture>"]
    if phone:
        out += [f'<source media="{PHONE} and (prefers-color-scheme: dark)" srcset="{base}/{name}-phone-dark.svg">',
                f'<source media="{PHONE}" srcset="{base}/{name}-phone-light.svg">']
    out += [f'<source media="(prefers-color-scheme: dark)" srcset="{base}/{name}-dark.svg">', f'<img src="{base}/{name}-light.svg"{" " + size if size else ""} alt="{alt}">', "</picture>"]
    return "".join(out)


def readme() -> str:
    full = 'width="100%"'

    def heading(slug: str, words: str) -> list[str]:
        return ["<p><br>" + picture("h-" + slug, words) + "</p>", ""]

    def row(p: dict, first: bool) -> str:
        kinds = [k for k in ("live", "download", "code") if k in p]
        edge = "first-" if first else ""
        share = f'width="{100 - round(100 * LINK) * len(kinds)}%"'
        cell = f'width="{round(100 * LINK)}%"'
        # no spaces between the pictures, or the thin line under the row would have gaps
        return "".join([f'<a href="{SITE}/work/{p["page"]}">' + picture("p-" + p["id"], f"{p['name']}. {p['line']} {' '.join(p['fact'])}.", share, True) + "</a>"]
                       + [f'<a href="{p[k]}">' + picture(f"l-{edge}{k}", f"{p['name']} {k}", cell, True) + "</a>" for k in kinds])

    intro = f"Kavin Krish Vijay. {ROLE.replace('&', 'and')}. {LINE} Chennai. Open to internships 2027."
    out = ["<!-- Drawn by scripts/build.py. Edit the lists there, not this file. The numbers are redrawn nightly by .github/workflows/profile.yml -->", "",
           "<p>" + picture("hero", intro, full, True) + "</p>", ""]
    out += heading("work", "Selected work") + ["<p>" + "<br>".join(row(p, i == 0) for i, p in enumerate(PROJECTS)) + "</p>", "",
            f'<p align="right"><a href="{SITE}/work">' + picture("more", f"All {TOTAL_PROJECTS} projects") + "</a></p>", ""]
    out += heading("tools", "Main tools") + ["<p>" + picture("stack", tools_text(), full, True) + "</p>", ""]
    out += heading("numbers", "In numbers") + ["<p>" + picture("stats", "Contributions over the last 12 months, week by week, and the languages used most.", full, True, RAW) + "</p>", ""]
    out += heading("hello", "Say hello") + ["<p>" + "".join(f'<a href="{url}">' + picture("c-" + label.lower(), label) + "</a>" for label, url in CONTACT) + "</p>", ""]
    return "\n".join(out)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    files = {}
    for name, t in THEMES.items():
        for phone in (False, True):
            tag = f"-phone-{name}" if phone else f"-{name}"
            files["hero" + tag] = hero(t, phone)
            files["stack" + tag] = stack(t, phone)
            for i, p in enumerate(PROJECTS):
                files["p-" + p["id"] + tag] = project(p, t, phone, i == 0)
            for kind in ("live", "download", "code"):
                files[f"l-{kind}{tag}"] = link(kind, t, phone, False)
                if kind in PROJECTS[0]:
                    files[f"l-first-{kind}{tag}"] = link(kind, t, phone, True)
        for slug, first, second in (("work", "Selected", "work"), ("tools", "Main", "tools"), ("numbers", "In", "numbers"), ("hello", "Say", "hello")):
            files[f"h-{slug}-{name}"] = title(first, second, t)
        files[f"more-{name}"] = more(f"All {TOTAL_PROJECTS} projects", t)
        for label, _ in CONTACT:
            files[f"c-{label.lower()}-{name}"] = more(label, t, 15.5, 26)
    for old in OUT.glob("*.svg"):
        if old.stem not in files:
            old.unlink()
    for stem, body in files.items():
        (OUT / f"{stem}.svg").write_text(body, encoding="utf8", newline="\n")
    (ROOT / "README.md").write_text(readme(), encoding="utf8", newline="\n")
    print(f"{len(files)} pictures, {sum(map(len, files.values())) // 1024} KB, and README.md")


if __name__ == "__main__":
    main()
