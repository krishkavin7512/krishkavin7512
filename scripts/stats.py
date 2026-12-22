#!/usr/bin/env python3
"""Draws the numbers panel from GitHub's own data: once for dark and light, once for computers and phones.

    GITHUB_TOKEN=... python scripts/stats.py dist [login]

Runs every night in .github/workflows/profile.yml.
"""
from __future__ import annotations

import json
import math
import os
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from kit import BLUE, BLUE_SOFT, THEMES, rule, svg, text, width

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection { contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } } }
    repositoriesContributedTo(first: 1, includeUserRepositories: false,
      contributionTypes: [COMMIT, PULL_REQUEST, PULL_REQUEST_REVIEW, REPOSITORY]) { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      nodes { name languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } } }
    }
  }
}
"""

# markup and notebooks fill up bytes without saying much; "PureBasic" is GitHub misreading TensorFlow model files
SKIP = {"Jupyter Notebook", "HTML", "CSS", "SCSS", "Makefile", "Dockerfile", "Batchfile", "PowerShell", "Shell",
        "Procfile", "Mako", "PureBasic", "VBScript"}
DAYS = ["Mondays", "Tuesdays", "Wednesdays", "Thursdays", "Fridays", "Saturdays", "Sundays"]


def fetch(login: str, token: str) -> dict:
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
                                 {"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-page"})
    with urllib.request.urlopen(req, timeout=30) as res:
        data = json.load(res)
    if "errors" in data:
        raise SystemExit(f"GitHub said: {data['errors']}")
    return data["data"]["user"]


def summarise(user: dict, login: str) -> dict:
    cal = user["contributionsCollection"]["contributionCalendar"]
    active = [0] * 7  # days with any work, so one huge day can't win on its own
    for week in cal["weeks"]:
        for d in week["contributionDays"]:
            active[date.fromisoformat(d["date"]).weekday()] += d["contributionCount"] > 0
    sizes: dict[str, int] = {}
    for repo in user["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            if edge["node"]["name"] not in SKIP:
                sizes[edge["node"]["name"]] = sizes.get(edge["node"]["name"], 0) + edge["size"]
    total = sum(sizes.values()) or 1
    langs = [(n, s / total) for n, s in sorted(sizes.items(), key=lambda kv: -kv[1])[:5]]
    rest = 1 - sum(s for _, s in langs)
    return dict(total=cal["totalContributions"], weeks=[sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]][-52:],
                langs=langs + ([("Other", rest)] if rest > .005 else []),
                rows=[("contributions in 12 months", f"{cal['totalContributions']:,}"), ("public repos", str(sum(r["name"].lower() != login.lower() for r in user["repositories"]["nodes"]))),
                      ("team repos", str(user["repositoriesContributedTo"]["totalCount"])), ("busiest day", DAYS[active.index(max(active))])])


def chart(weeks: list[int], y: float, w: float, h: float, t: dict) -> str:
    """One point per week. Heights use a square root, so quiet weeks stay visible beside a very busy one."""
    top = math.sqrt(max(weeks) or 1)
    pts = [(w * i / (len(weeks) - 1), y + h - (h - 2) * math.sqrt(n) / top) for i, n in enumerate(weeks)]
    line = "M" + "L".join(f"{px:.1f} {py:.1f}" for px, py in pts)
    return (f'<defs><linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{t["blue"]}" stop-opacity=".22"/><stop offset="1" stop-color="{t["blue"]}" stop-opacity="0"/></linearGradient></defs>'
            f'<path d="{line}L{w} {y + h}L0 {y + h}Z" fill="url(#a)"/>{rule(y + h + .5, 0, w, t)}<path d="{line}" stroke="{t["blue"]}" stroke-width="1.4" stroke-linejoin="round"/>')


def languages(langs: list, y: float, w: float, t: dict) -> tuple[str, float]:
    dark = t is THEMES["dark"]
    colours = [BLUE, BLUE_SOFT, t["fg"], "#b4baff" if dark else "#b0b3c4", "#4a5080" if dark else "#4a5080", t["line"]]
    b, x = [f'<clipPath id="l"><rect y="{y}" width="{w}" height="4" rx="2"/></clipPath><g clip-path="url(#l)">'], 0.0
    for (_, share), c in zip(langs, colours):
        b.append(f'<rect x="{x:.1f}" y="{y}" width="{w * share + .5:.1f}" height="4" fill="{c}"/>')
        x += w * share
    b.append("</g>")
    x, y = 0.0, y + 25
    for (name, share), c in zip(langs, colours):
        label = f"{name} {share * 100:.0f}%"
        need = 12 + width("MR", label, 12.5) + 18
        if x + need - 18 > w:
            x, y = 0.0, y + 21
        b.append(f'<circle cx="{x + 3:.1f}" cy="{y - 4}" r="3" fill="{c}"/>' + text("MR", round(x + 12, 1), y, 12.5, t["sub"], label))
        x += need
    return "".join(b), y


def draw(s: dict, t: dict, phone: bool) -> str:
    w, cols, size = (308, 2, 25) if phone else (846, 4, 32)
    b = []
    for i, (label, value) in enumerate(s["rows"]):
        x, y = i % cols * (178 if phone else w / cols), i // cols * 64  # the first phone column holds the longest label
        b += [text("MM", x, y + 30, size, t["fg"], value, spacing=round(-.02 * size, 2)), text("MR", x, y + 50, 12.5, t["dim"], label)]
    y = 64 * math.ceil(len(s["rows"]) / cols) + 8
    b.append(chart(s["weeks"], y, w, 60, t))
    body, y = languages(s["langs"], y + 84, w, t)
    stamp = "Updated " + datetime.now(timezone(timedelta(hours=5, minutes=30))).strftime("%d %b %Y").lstrip("0")
    b.append(body)
    if phone:
        y += 24
        b.append(text("MR", 0, y, 11.5, t["dim"], stamp))
    else:
        b.append(text("MR", w, y, 12.5, t["dim"], stamp, "end"))
    return svg(w, y + 8, "".join(b), title=f"{s['total']:,} contributions in the last 12 months")


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    login = sys.argv[2] if len(sys.argv) > 2 else "krishkavin7512"
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        raise SystemExit("set GITHUB_TOKEN")
    s = summarise(fetch(login, token), login)
    out.mkdir(exist_ok=True)
    for name, t in THEMES.items():
        (out / f"stats-{name}.svg").write_text(draw(s, t, False), encoding="utf8", newline="\n")
        (out / f"stats-phone-{name}.svg").write_text(draw(s, t, True), encoding="utf8", newline="\n")
    print(f"drew {s['total']:,} contributions")


if __name__ == "__main__":
    main()
