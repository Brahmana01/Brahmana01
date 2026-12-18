"""Render visible GitHub contribution data into self-contained SVGs; stdlib only."""
from __future__ import annotations
import argparse
import datetime as dt
import html
import json
import math
import os
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "activity"
COLORS = ("#263650", "#274778", "#3665ae", "#9c2857", "#e04b6d")
GOLD = "#f1ca80"
WHITE = "#f0f5ff"
MUTED = "#b7c9e4"


def txt(x, y, message, size=16, fill=WHITE, bold=False, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" '
            f'fill="{fill}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">'
            f'{html.escape(str(message))}</text>')


def base(height, title, content):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}" role="img">
<title>{html.escape(title)}</title>
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#09172e"/><stop offset=".55" stop-color="#14274a"/><stop offset="1" stop-color="#491630"/></linearGradient></defs>
<rect width="1200" height="{height}" rx="20" fill="url(#bg)"/>
<rect x="1" y="1" width="1198" height="{height-2}" rx="19" fill="none" stroke="#a5875b" stroke-opacity=".75"/>
{content}
</svg>
'''


def color(count, maximum):
    if count == 0:
        return COLORS[0]
    return COLORS[min(4, max(1, math.ceil(4 * count / max(1, maximum))))]


def placeholder():
    messages = {
        "overview.svg": ("GitHub activity", "Contribution totals are populated by the first successful workflow run.", 160),
        "snake.svg": ("Blaugrana contribution snake", "Run Refresh Blaugrana Activity to create the contribution animation.", 170),
        "contribution-3d.svg": ("3D contribution field", "The chart will show the latest 16 weeks of available contribution data.", 170),
    }
    for filename, (title, message, height) in messages.items():
        content = txt(40, 56, title, 28, bold=True) + txt(40, 103, message, 18, MUTED)
        (OUT / filename).write_text(base(height, title, content), encoding="utf-8")


def fetch(username, token):
    query = """query($login:String!) {
      user(login:$login) {
        login
        repositories(privacy:PUBLIC, ownerAffiliations:[OWNER]) { totalCount }
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks { contributionDays { date contributionCount weekday } }
          }
        }
      }
    }"""
    body = json.dumps({"query": query, "variables": {"login": username}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", data=body, headers={
        "Authorization": "Bearer " + token, "Content-Type": "application/json",
        "User-Agent": "Blaugrana-Profile-Activity", "Accept": "application/json",
    })
    with urllib.request.urlopen(req, timeout=40) as response:
        data = json.load(response)
    if data.get("errors"):
        raise RuntimeError("GitHub GraphQL error: " + "; ".join(e.get("message", "unknown") for e in data["errors"]))
    user = data.get("data", {}).get("user")
    if not user:
        raise RuntimeError("GitHub user was not found.")
    return user


def overview(user, cal, days):
    active = sum(d["contributionCount"] > 0 for d in days)
    top = max((d["contributionCount"] for d in days), default=0)
    dates = sorted(d["date"] for d in days)
    date_range = f"{dates[0]} to {dates[-1]}" if dates else "No contribution days returned"
    data = [(cal["totalContributions"], "Visible contributions"), (user["repositories"]["totalCount"], "Public repositories"), (active, "Active days"), (top, "Most in one day")]
    body = txt(34, 50, "ACTIVITY OVERVIEW", 25, bold=True) + txt(1166, 48, date_range, 15, MUTED, anchor="end")
    for i, (value, label) in enumerate(data):
        x = 32 + i * 292
        body += f'<rect x="{x}" y="73" width="260" height="108" rx="13" fill="#09162d" fill-opacity=".76" stroke="#667899" stroke-opacity=".68"/>'
        body += txt(x + 18, 122, f"{value:,}", 34, GOLD, True) + txt(x + 18, 153, label, 15, MUTED)
    body += txt(34, 211, "Source: GitHub GraphQL · Visible contribution calendar and owned public repositories", 13, MUTED)
    return base(230, "GitHub activity overview", body)


def snake(weeks):
    max_count = max((d["contributionCount"] for w in weeks for d in w["contributionDays"]), default=1)
    n = len(weeks)
    step = min(20, 1058 / max(1, n))
    x0, y0 = 84, 93
    def coord(i, j):
        return (x0 + i * step, y0 + j * 20)
    cells = {(i, d["weekday"]): d for i, w in enumerate(weeks) for d in w["contributionDays"]}
    # Weave all seven days in alternating columns: a continuous path.
    order = [(i, j) for i in range(n) for j in (range(7) if i % 2 == 0 else range(6, -1, -1))]
    duration = 40
    body = txt(36, 47, "BLAUGRANA CONTRIBUTION SNAKE", 25, bold=True)
    body += txt(1164, 45, "Visible contribution calendar", 15, MUTED, anchor="end")
    for j, label in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        body += txt(68, y0 + j * 20 + 5, label, 12, MUTED, anchor="end")
    lastmonth = None
    for i, w in enumerate(weeks):
        if not w["contributionDays"]:
            continue
        month = dt.date.fromisoformat(w["contributionDays"][0]["date"]).strftime("%b")
        if month != lastmonth:
            body += txt(coord(i, 0)[0], 76, month, 11, MUTED)
            lastmonth = month
    for k, (i, j) in enumerate(order):
        d = cells.get((i, j))
        if d is None:
            continue
        x, y = coord(i, j)
        count = d["contributionCount"]
        fill = color(count, max_count)
        body += f'<rect x="{x-7:.1f}" y="{y-7:.1f}" width="14" height="14" rx="3" fill="{fill}"><title>{d["date"]}: {count} contributions</title>'
        if count:
            t = min(.94, .025 + .9*k/max(1, len(order)-1))
            body += f'<animate attributeName="fill" values="{fill};{fill};{COLORS[0]};{COLORS[0]};{fill}" keyTimes="0;{t:.5f};{t+.009:.5f};.985;1" dur="{duration}s" repeatCount="indefinite"/>'
        body += '</rect>'
    if order:
        # Return outside the chart without crossing it for the next loop.
        full_path = [coord(i, j) for i, j in order]
        fx, fy = full_path[0]
        trail = [full_path[-1], (full_path[-1][0], 230), (fx, 230), (fx, fy)]
        times = [i*.94/max(1,len(full_path)-1) for i in range(len(full_path))] + [.955,.975,1]
        values = ';'.join(f'{x:.2f} {y:.2f}' for x,y in full_path + trail[1:])
        timing = ';'.join(f'{t:.6f}' for t in times)
        for offset,r,c in [(0.33,4,"#754a80"),(0.22,5,"#ae3761"),(0.11,6,"#e54970"),(0,7,GOLD)]:
            body += f'<g transform="translate({fx:.2f} {fy:.2f})"><circle r="{r}" fill="{c}" stroke="#0d1930" stroke-width="1"/><animateTransform attributeName="transform" type="translate" values="{values}" keyTimes="{timing}" dur="{duration}s" begin="{offset}s" repeatCount="indefinite" calcMode="linear"/></g>'
    body += txt(84, 261, "Less", 13, MUTED)
    for i, c in enumerate(COLORS):
        body += f'<rect x="{126+i*18}" y="250" width="14" height="14" rx="3" fill="{c}"/>'
    body += txt(223, 261, "More", 13, MUTED)
    return base(280, "Blaugrana annual contribution snake", body)


def contribution_3d(weeks):
    recent = weeks[-16:]
    max_count = max((d["contributionCount"] for w in recent for d in w["contributionDays"]), default=0)
    body = txt(36, 50, "3D CONTRIBUTION FIELD", 25, bold=True)
    body += txt(36, 77, f"Latest {len(recent)} weeks · column height reflects contribution count", 15, MUTED)
    body += txt(1164, 50, f"Peak: {max_count} per day", 15, GOLD, True, "end")
    # Projection: x advances across weeks, weekday moves toward the front.
    # Draw back-to-front so nearer bars properly cover those behind.
    def pos(i, j):
        return 155 + i * 51 + j * 23, 186 + j * 20 - i * 1.9
    body += '<g stroke="#7a98b8" stroke-opacity=".2" stroke-width="1" fill="none">'
    for i in range(len(recent) + 1):
        a, b = pos(i, 0), pos(i, 7)
        body += f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}"/>'
    for j in range(8):
        a, b = pos(0, j), pos(len(recent), j)
        body += f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}"/>'
    body += '</g>'
    all_cells = [(i, d["weekday"], d) for i, w in enumerate(recent) for d in w["contributionDays"]]
    for i, j, d in sorted(all_cells, key=lambda t: pos(t[0], t[1])[1]):
        x, y = pos(i, j)
        count = d["contributionCount"]
        h = 4 if count == 0 else 8 + 83 * (count / max(1, max_count)) ** .7
        c = color(count, max_count)
        body += f'<g><title>{d["date"]}: {count}</title><path d="M{x} {y} l21 0 v{-h:.2f} l-21 0 Z" fill="{c}" stroke="#111f33" stroke-width=".7"/><path d="M{x+21} {y} l10 -8 v{-h:.2f} l-10 8Z" fill="{c}" stroke="#172139" stroke-width="1" opacity=".7"/><path d="M{x} {y-h:.2f} l21 0 l10 -8 l-21 0Z" fill="{c}" stroke="#afc2dd" stroke-opacity=".5" stroke-width=".9"/></g>'
    if recent:
        first = next((d["date"] for w in recent for d in w["contributionDays"]), "")
        last = next((d["date"] for w in reversed(recent) for d in reversed(w["contributionDays"])), "")
        body += txt(35, 361, first, 14, MUTED) + txt(1165, 361, last, 14, MUTED, anchor="end")
    return base(382, "Recent contributions, isometric bars", body)


def render(user):
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    # Build all images before writing. A failed fetch never replaces existing data.
    images = {"overview.svg": overview(user, cal, days), "snake.svg": snake(weeks), "contribution-3d.svg": contribution_3d(weeks)}
    for name, svg in images.items():
        (OUT / name).write_text(svg, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--placeholder", action="store_true", help="Generate initial graphics without invented statistics.")
    parser.add_argument("--fixture", type=Path, help="Render from a local user object for offline testing.")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.placeholder:
        placeholder()
    elif args.fixture:
        render(json.loads(args.fixture.read_text(encoding="utf-8")))
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            parser.error("GITHUB_TOKEN is required; GitHub Actions supplies it automatically.")
        render(fetch(os.environ.get("GITHUB_USERNAME", "Brahmana01"), token))


if __name__ == "__main__":
    main()
