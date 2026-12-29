#!/usr/bin/env python3
"""Draws the last 26 weeks of GitHub contributions as a 3D skyline (assets/skyline.svg).

Runs daily from .github/workflows/skyline.yml. Uses only the Python standard library.

    GITHUB_TOKEN=... LOGIN=Karansahni18 python3 scripts/skyline.py
    python3 scripts/skyline.py --data contributions.json   # offline, for testing
"""
import argparse
import datetime as dt
import json
import math
import os
import pathlib
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
GLYPHS = json.loads((ROOT / "scripts" / "glyphs.json").read_text())
WEEKS = 26
WIDTH, HEIGHT = 880, 480

QUERY = """query($login: String!) { user(login: $login) { contributionsCollection {
  contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } } } } }"""

# Camera: the same angle as every other graphic in this README.
TURN, TILT = math.radians(27), math.radians(39)
CT, ST, SP, CP = math.cos(TURN), math.sin(TURN), math.sin(TILT), math.cos(TILT)
ORIGIN = (112, 428)
CELL, GAP = 22, 5
STEP = CELL + GAP
TALLEST = 118

# One colour set per activity level: left wall, front wall, roof.
LEVELS = [
    None,
    ("#2a2bff", "#4f7dff", "#cfeeff"),
    ("#4a2bff", "#8a4dff", "#e6dcff"),
    ("#6a24e8", "#e0469f", "#ffe0ee"),
    ("#8a2be2", "#ff6a6a", "#fff0e2"),
]


def fetch(login, token):
    """Ask GitHub for the contribution calendar. Returns (total, [(date, count), ...])."""
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        body = json.load(response)
    if body.get("errors") or not (body.get("data") or {}).get("user"):
        raise SystemExit(f"GitHub did not return a calendar: {body.get('errors') or body}")
    calendar = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [(d["date"], d["contributionCount"]) for w in calendar["weeks"] for d in w["contributionDays"]]
    return calendar["totalContributions"], days


def streaks(days):
    """Current and longest run of days with at least one contribution."""
    counts = [count for _, count in sorted(days)]
    longest = run = 0
    for count in counts:
        run = run + 1 if count else 0
        longest = max(longest, run)
    if counts and counts[-1] == 0:  # today may simply not have a commit yet
        counts = counts[:-1]
    current = 0
    for count in reversed(counts):
        if not count:
            break
        current += 1
    return current, longest


def project(x, y, z=0.0):
    return ORIGIN[0] + x * CT - y * ST, ORIGIN[1] - (x * ST + y * CT) * SP - z * CP


def shape(points):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points) + "Z"


def text(face, string, x, y, size, place=None):
    """Return (path data, width) for a line of text drawn as outlines, so no font is needed."""
    font = GLYPHS[face]
    scale, cursor, out = size / font["upm"], 0.0, []
    for char in string:
        advance, commands = font["glyphs"][char]
        for command in commands:
            pairs = zip(command[1::2], command[2::2])
            spots = [(x + cursor + px * scale, y - py * scale) for px, py in pairs]
            if place:
                spots = [place(a, b) for a, b in spots]
            out.append(command[0] + " ".join(f"{a:.1f} {b:.1f}" for a, b in spots))
        cursor += advance * scale
    return "".join(out), cursor


def level(count, peak):
    if count == 0:
        return 0
    share = math.sqrt(count / peak)
    return 1 if share <= 0.3 else 2 if share <= 0.42 else 3 if share <= 0.65 else 4


def tower(x, y, count, peak, week, defs):
    base = [project(x, y), project(x + CELL, y), project(x + CELL, y + CELL), project(x, y + CELL)]
    if count == 0:
        return f'<path d="{shape(base)}" fill="#5a5cff" opacity=".2"/>'
    lvl = level(count, peak)
    high = 10 + (TALLEST - 10) * math.sqrt(count / peak)
    a, b, c, d = base
    roof = [project(x, y, high), project(x + CELL, y, high), project(x + CELL, y + CELL, high), project(x, y + CELL, high)]
    name = f"t{len(defs)}"
    # The tower slides down inside a window whose bottom edge is its own footprint.
    window = shape([a, b, (b[0], b[1] - 400), (d[0], d[1] - 400), d])
    defs.append(f'<clipPath id="{name}"><path d="{window}"/></clipPath>')
    return (
        f'<g clip-path="url(#{name})"><g class="t" style="--d:{high * CP * 0.7:.0f}px;animation-delay:{week * 0.11:.2f}s">'
        f'<path d="{shape([roof[0], roof[3], d, a])}" fill="url(#l{lvl})"/>'
        f'<path d="{shape([roof[0], roof[1], b, a])}" fill="url(#f{lvl})"/>'
        f'<path d="{shape(roof)}" fill="{LEVELS[lvl][2]}" stroke="#fff" stroke-width=".6"/></g></g>'
    )


def draw(total, days):
    current, longest = streaks(days)
    weeks, week = [], []
    for date, count in sorted(days):
        day = dt.date.fromisoformat(date)
        row = (day.weekday() + 1) % 7  # Sunday first, like GitHub
        if row == 0 and week:
            weeks.append(week)
            week = []
        week.append((day, row, count))
    weeks.append(week)
    weeks = weeks[-WEEKS:]
    peak = max(1, max(count for w in weeks for _, _, count in w))

    defs, towers, labels = [], [], []
    for lvl, colours in enumerate(LEVELS):
        if not colours:
            continue
        for key, colour in (("l", colours[0]), ("f", colours[1])):
            defs.append(
                f'<linearGradient id="{key}{lvl}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{colour}"/>'
                f'<stop offset="1" stop-color="{colour}" stop-opacity=".45"/></linearGradient>'
            )
    # Far to near, so closer towers cover the ones behind them.
    for row in range(7):
        for index in reversed(range(len(weeks))):
            for day, day_row, count in weeks[index]:
                if day_row == row:
                    towers.append(tower(index * STEP, (6 - row) * STEP, count, peak, index, defs))

    seen = None
    for index, w in enumerate(weeks):
        month = w[0][0].strftime("%b")
        if month != seen and index < len(weeks) - 1:
            if seen is not None or w[0][0].day <= 7:
                path, _ = text("text", month, index * STEP, 48, 19, lambda px, py: project(px, -py))
                labels.append(path)
            seen = month

    slab = 7 * STEP - GAP
    long = len(weeks) * STEP - GAP
    m = 12
    plate = shape([project(-m, -m), project(long + m, -m), project(long + m, slab + m), project(-m, slab + m)])
    left = shape([project(-m, -m), project(-m, slab + m), project(-m, slab + m, -14), project(-m, -m, -14)])
    front = shape([project(-m, -m), project(long + m, -m), project(long + m, -m, -14), project(-m, -m, -14)])

    streak = current if current >= 3 else longest
    streak_label = "days in a row, and counting" if current >= 3 else "days, longest streak this year"
    number, number_width = text("display", f"{total:,}", 40, 84, 60)
    number2, _ = text("display", str(streak), 40, 176, 60)
    caption, _ = text("text", "contributions in the last year", 42, 112, 20)
    caption2, _ = text("text", streak_label, 42, 204, 20)
    summary = f"{total:,} contributions in the last year. {streak} {streak_label}."

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="{summary}"><title>{summary}</title>
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0a0b4a"/><stop offset=".55" stop-color="#10106a"/><stop offset="1" stop-color="#2a0f63"/></linearGradient>
<radialGradient id="ga" cx=".25" cy=".8" r=".6"><stop offset="0" stop-color="#3b3bff" stop-opacity=".5"/><stop offset="1" stop-color="#3b3bff" stop-opacity="0"/></radialGradient>
<radialGradient id="gb" cx=".85" cy=".3" r=".5"><stop offset="0" stop-color="#ff4f86" stop-opacity=".38"/><stop offset="1" stop-color="#ff4f86" stop-opacity="0"/></radialGradient>
<clipPath id="r"><rect width="{WIDTH}" height="{HEIGHT}" rx="28"/></clipPath>{''.join(defs)}</defs>
<style>.t{{animation:t 9s ease-in-out infinite}}@keyframes t{{0%,16%,100%{{transform:none}}7%{{transform:translateY(var(--d))}}}}@media (prefers-reduced-motion:reduce){{.t{{animation:none}}}}</style>
<g clip-path="url(#r)"><path fill="url(#bg)" d="M0 0h{WIDTH}v{HEIGHT}H0z"/><path fill="url(#ga)" d="M0 0h{WIDTH}v{HEIGHT}H0z"/><path fill="url(#gb)" d="M0 0h{WIDTH}v{HEIGHT}H0z"/>
<path d="{left}" fill="#2a2bff"/><path d="{front}" fill="#c93f9a"/><path d="{plate}" fill="#14156e" stroke="#6d72ff"/>
{''.join(towers)}
<path fill="#cdd2ff" d="{''.join(labels)}"/>
<path fill="#fff" d="{number}{number2}"/><path fill="#d5d9ff" d="{caption}{caption2}"/></g></svg>
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", help="JSON file with total and days, instead of asking GitHub")
    parser.add_argument("--out", default=str(ROOT / "assets" / "skyline.svg"))
    args = parser.parse_args()
    if args.data:
        saved = json.loads(pathlib.Path(args.data).read_text())
        total, days = saved["total"], [tuple(d) for d in saved["days"]]
    else:
        total, days = fetch(os.environ["LOGIN"], os.environ["GITHUB_TOKEN"])
    pathlib.Path(args.out).write_text(draw(total, days))
    print(f"{args.out}: {total} contributions, current streak {streaks(days)[0]}")


if __name__ == "__main__":
    main()
