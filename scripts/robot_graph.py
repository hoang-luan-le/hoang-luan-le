"""Draw the last year of GitHub contributions as a robot scanning a grid.

Usage: python scripts/robot_graph.py USERNAME OUTPUT_FOLDER   (needs GITHUB_TOKEN)
"""

import json
import os
import sys
import urllib.request
from pathlib import Path

QUERY = """query($login: String!) { user(login: $login) { contributionsCollection {
  contributionCalendar { totalContributions weeks { firstDay contributionDays {
    weekday contributionCount contributionLevel } } } } } }"""
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
COLORS = ["#14253a", "#175072", "#1a7fb0", "#2fb4e8", "#a5ecff"]
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
LOOP, SCAN = 18, 0.62  # seconds, and the share of the loop spent scanning


def fetch(login):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        answer = json.load(response)
    if answer.get("errors"):
        raise SystemExit(answer["errors"])
    return answer["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def draw(calendar, weeks_shown, width):
    weeks = calendar["weeks"][-weeks_shown:]
    left, top, step = 40, 118, (width - 80) / len(weeks)
    size, bottom = step * 0.8, top + 7 * step
    height = round(bottom + 62)
    text = 'font-family="Segoe UI,Helvetica,Arial,sans-serif"'

    cells, labels, previous = [], [], None
    for w, week in enumerate(weeks):
        x = left + w * step
        month = int(week["firstDay"][5:7]) - 1
        if previous is not None and month != previous and w < len(weeks) - 1:
            labels.append(f'<text x="{x:.1f}" y="{bottom + 28:.0f}">{MONTHS[month]}</text>')
        previous = month
        for day in week["contributionDays"]:
            y = top + day["weekday"] * step
            box = f'x="{x:.1f}" y="{y:.1f}" width="{size:.1f}" height="{size:.1f}" rx="{size / 5:.1f}"'
            cells.append(f'<rect {box} fill="{COLORS[0]}"/>')
            level = LEVELS.index(day["contributionLevel"])
            if level:
                delay = (w + 0.4) / len(weeks) * SCAN * LOOP - LOOP
                cells.append(f'<rect class="on" {box} fill="{COLORS[level]}" style="animation-delay:{delay:.2f}s"/>')

    travel, start = (len(weeks) - 1) * step, left + size / 2
    robot = (
        f'<g class="robot"><path d="M{start - size * .62:.1f} {top - 14}h{size * 1.24:.1f}l6 {7 * step + 8:.0f}h-{size * 1.24 + 12:.1f}z" fill="#5fdcff" opacity=".22"/>'
        f'<g transform="translate({start:.1f} 0)"><path d="M-34 66h68v26q0 8-8 8h-52q-8 0-8-8z" fill="#e3eef7"/>'
        '<path d="M-20 100h40l-5 9h-30z" fill="#7f9ab3"/><rect x="-22" y="74" width="44" height="16" rx="8" fill="#0d1b2b"/>'
        '<circle class="eye" cx="-9" cy="82" r="4.5" fill="#5fdcff"/><circle class="eye" cx="9" cy="82" r="4.5" fill="#5fdcff"/>'
        '<circle cx="-20" cy="62" r="9" fill="#cfdeea"/><circle cx="20" cy="62" r="9" fill="#cfdeea"/></g></g>'
    )
    total = f'{calendar["totalContributions"]:,} contributions in the last year'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img"><title>{total}</title>
<style>.on{{animation:on {LOOP}s linear infinite}}.robot{{animation:move {LOOP}s linear infinite}}.eye{{animation:blink 4s infinite}}
@keyframes on{{0%{{opacity:0}}.8%,36%{{opacity:1}}38%,to{{opacity:1}}}}
@keyframes move{{0%{{transform:none}}{SCAN * 100:.0f}%,88%{{transform:translateX({travel:.1f}px)}}to{{transform:none}}}}
@keyframes blink{{0%,94%,to{{opacity:1}}97%{{opacity:0}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<rect width="{width}" height="{height}" rx="22" fill="#0c1828"/>
<text x="{left}" y="38" {text} font-size="24" font-weight="600" fill="#eef7ff">{total}</text>
<rect x="{left - 12}" y="54" width="{width - 56}" height="8" rx="4" fill="#27405a"/>
{''.join(cells)}
<g {text} font-size="18" fill="#a9bfd3">{''.join(labels)}</g>
{robot}
</svg>"""


if __name__ == "__main__":
    user, folder = sys.argv[1], Path(sys.argv[2])
    data = fetch(user)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "robot-graph.svg").write_text(draw(data, 53, 1280), encoding="utf-8")
    (folder / "robot-graph-phone.svg").write_text(draw(data, 22, 640), encoding="utf-8")
