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
from datetime import date, datetime, timezone
from pathlib import Path

from kit import BLUE, BLUE_SOFT, THEMES, panel, svg, text, width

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
                rows=[("Public repos", str(sum(r["name"].lower() != login.lower() for r in user["repositories"]["nodes"]))),
                      ("Team repos", str(user["repositoriesContributedTo"]["totalCount"])), ("Busiest day", DAYS[active.index(max(active))])])


def chart(weeks: list[int], x: float, y: float, w: float, h: float, t: dict) -> str:
    """One bar per week. Heights use a square root, so quiet weeks stay visible beside a very busy one."""
    top, step, b = math.sqrt(max(weeks) or 1), w / len(weeks), [f'<path d="M{x} {y + h + .5}H{x + w}" stroke="{t["line"]}"/>']
    for i, n in enumerate(weeks):
        bh = h * math.sqrt(n) / top
        if n:
            b.append(f'<rect x="{x + i * step:.1f}" y="{y + h - bh:.1f}" width="{step * .62:.1f}" height="{bh:.1f}" rx="1.5" fill="{t["blue"]}"/>')
    return "".join(b)


def languages(langs: list, x: float, y: float, w: float, t: dict) -> tuple[str, float]:
    colours = [BLUE, BLUE_SOFT, t["fg"], "#b4baff" if t is THEMES["dark"] else "#a9a596", "#4a5080", t["line"]]
    b, cx = [f'<clipPath id="l"><rect x="{x}" y="{y}" width="{w}" height="10" rx="5"/></clipPath><g clip-path="url(#l)">'], x
    for (_, share), c in zip(langs, colours):
        b.append(f'<rect x="{cx:.1f}" y="{y}" width="{w * share + .5:.1f}" height="10" fill="{c}"/>')
        cx += w * share
    b.append("</g>")
    lx, ly = x, y + 34
    for (name, share), c in zip(langs, colours):
        label = f"{name} {share * 100:.0f}%"
        need = 14 + width("GM", label, 11.5) + 16
        if lx + need - 16 > x + w:
            lx, ly = x, ly + 22
        b.append(f'<circle cx="{lx + 4:.1f}" cy="{ly - 4}" r="4" fill="{c}"/>' + text("GM", round(lx + 14, 1), ly, 11.5, t["sub"], label))
        lx += need
    return "".join(b), ly


def draw(s: dict, t: dict, phone: bool) -> str:
    w, h, pad = (400, 540, 24) if phone else (846, 300, 34)
    stamp = "Updated " + datetime.now(timezone.utc).strftime("%d %b %Y").lstrip("0")
    left = w - 2 * pad if phone else 236
    b = [text("GM", pad, 46, 11, t["dim"], "LAST 12 MONTHS", spacing=1.4),
         text("MS", pad - 2, 112, 58, t["fg"], f"{s['total']:,}"), text("IS", pad, 144, 27, t["blue"], "contributions")]
    for i, (k, v) in enumerate(s["rows"]):
        y = 188 + i * 32
        b += [f'<path d="M{pad} {y - 21}H{pad + left}" stroke="{t["line"]}"/>', text("GM", pad, y, 12, t["dim"], k), text("GM", pad + left, y, 12, t["fg"], v, "end")]
    if phone:
        b.append(chart(s["weeks"], pad, 296, w - 2 * pad, 104, t))
        body, _ = languages(s["langs"], pad, 430, w - 2 * pad, t)
        b += [body, text("GM", pad, h - 22, 10.5, t["dim"], stamp)]
    else:
        x = 322
        b += [text("GM", w - pad, 46, 11, t["dim"], stamp, "end"), text("GM", x, 46, 11, t["dim"], "WEEK BY WEEK", spacing=1.4), chart(s["weeks"], x, 76, w - pad - x, 120, t)]
        b.append(languages(s["langs"], x, 224, w - pad - x, t)[0])
    return svg(w, h, panel(w, h, t) + "".join(b), title=f"{s['total']:,} contributions in the last 12 months")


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
