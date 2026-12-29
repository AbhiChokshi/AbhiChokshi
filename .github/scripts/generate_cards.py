#!/usr/bin/env python3
"""Generate Tokyo Night SVG cards for AbhiChokshi's GitHub profile README.

Zero external dependencies. Queries only public GitHub REST API endpoints so
profile cards never break when third-party Vercel stats deployments pause.
"""

import html
import json
import os
import textwrap
import urllib.request

USERNAME = os.environ.get("GITHUB_USER", "AbhiChokshi")
OUT_DIR = os.environ.get("OUT_DIR", "assets")
TOKEN = os.environ.get("GITHUB_TOKEN", "")

FEATURED_REPOS = [
    ("Entitlement-Machine-Learning", "pin-entitlement-ml.svg"),
    ("React-Auth0-Role-Authenticator", "pin-react-auth0.svg"),
]

LANG_COLORS = {
    "TypeScript": "#3178c6",
    "JavaScript": "#f1e05a",
    "Python": "#3572A5",
    "Java": "#b07219",
    "HTML": "#e34c26",
    "CSS": "#663399",
    "Shell": "#89e051",
    "SQL": "#e38c00",
    "SCSS": "#c6538c",
    "Markdown": "#083fa1",
}


def gh_get(path: str):
    url = f"https://api.github.com{path}"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "AbhiChokshi-Profile-Cards"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def svg_wrap(w: int, h: int, title: str, body: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(title)}">
  <title>{html.escape(title)}</title>
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="10" fill="#1a1b27" stroke="#2f354f" stroke-width="1.5"/>
  {body}
</svg>
"""


def make_pin_card(repo: dict) -> str:
    name = repo["name"]
    desc = repo.get("description") or "Open-source project."
    lines = textwrap.wrap(desc, width=54)[:3]
    if len(textwrap.wrap(desc, width=54)) > 3:
        lines[-1] = lines[-1].rstrip(" .") + "…"
    lang = repo.get("language") or "Code"
    lcol = LANG_COLORS.get(lang, "#70a5fd")
    stars = repo.get("stargazers_count", 0)
    forks = repo.get("forks_count", 0)

    desc_svg = "".join(
        f'<text x="20" y="{58 + i * 17}" fill="#a9b1d6" font-family="ui-sans-serif, system-ui, -apple-system, Segoe UI, sans-serif" font-size="12.5">{html.escape(ln)}</text>'
        for i, ln in enumerate(lines)
    )
    body = f"""
  <g transform="translate(20, 20)" fill="none" stroke="#70a5fd" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
    <path d="M4 2.5A1.5 1.5 0 0 1 5.5 1h7A1.5 1.5 0 0 1 14 2.5v11a.5.5 0 0 1-.5.5h-9A1.5 1.5 0 0 1 3 12.5v-10A1.5 1.5 0 0 1 4 2.5Z"/>
    <path d="M3 11.5A1.5 1.5 0 0 1 4.5 10H14"/>
  </g>
  <text x="42" y="33" fill="#70a5fd" font-family="ui-sans-serif, system-ui, -apple-system, Segoe UI, sans-serif" font-size="14.5" font-weight="700">{html.escape(name)}</text>
  {desc_svg}
  <circle cx="25" cy="119" r="5" fill="{lcol}"/>
  <text x="35" y="123" fill="#c0caf5" font-family="ui-sans-serif, system-ui, -apple-system, Segoe UI, sans-serif" font-size="12">{html.escape(lang)}</text>
  <text x="150" y="123" fill="#a9b1d6" font-family="ui-sans-serif, system-ui, -apple-system, Segoe UI, sans-serif" font-size="12">★ {stars}</text>
  <text x="200" y="123" fill="#a9b1d6" font-family="ui-sans-serif, system-ui, -apple-system, Segoe UI, sans-serif" font-size="12">⑂ {forks}</text>
  <rect x="315" y="109" width="65" height="20" rx="10" fill="#24283b"/>
  <text x="347.5" y="123" text-anchor="middle" fill="#00F5D4" font-family="ui-monospace, SFMono-Regular, monospace" font-size="10">PUBLIC</text>
"""
    return svg_wrap(400, 140, name, body)


def make_stats_card(user: dict, repos: list) -> str:
    stars = sum(r.get("stargazers_count", 0) for r in repos)
    forks = sum(r.get("forks_count", 0) for r in repos)
    pub_repos = user.get("public_repos", len(repos))
    followers = user.get("followers", 0)
    since = (user.get("created_at") or "2018")[:4]

    rows = [
        ("Public Repositories", str(pub_repos), "#00F5D4"),
        ("Total Stars Earned", str(stars), "#f7b955"),
        ("Total Forks", str(forks), "#70a5fd"),
        ("Followers", str(followers), "#bb9af7"),
        ("Member Since", since, "#38bdae"),
    ]

    rows_svg = ""
    for i, (label, val, col) in enumerate(rows):
        y = 58 + i * 24
        rows_svg += f"""
  <circle cx="24" cy="{y - 4}" r="3.5" fill="{col}"/>
  <text x="36" y="{y}" fill="#c0caf5" font-family="ui-sans-serif, system-ui, -apple-system, Segoe UI, sans-serif" font-size="12.5">{html.escape(label)}</text>
  <text x="278" y="{y}" text-anchor="end" fill="#ffffff" font-family="ui-monospace, SFMono-Regular, monospace" font-size="13" font-weight="700">{html.escape(val)}</text>"""

    body = f"""
  <text x="20" y="30" fill="#70a5fd" font-family="ui-sans-serif, system-ui, -apple-system, Segoe UI, sans-serif" font-size="15" font-weight="700">{html.escape(USERNAME)}'s GitHub Stats</text>
  <line x1="20" y1="40" x2="280" y2="40" stroke="#2f354f" stroke-width="1"/>
  {rows_svg}
  <circle cx="342" cy="96" r="34" fill="none" stroke="#2f354f" stroke-width="5"/>
  <circle cx="342" cy="96" r="34" fill="none" stroke="#00F5D4" stroke-width="5" stroke-dasharray="176 214" stroke-linecap="round" transform="rotate(-90 342 96)"/>
  <text x="342" y="94" text-anchor="middle" fill="#00F5D4" font-family="ui-monospace, SFMono-Regular, monospace" font-size="12" font-weight="700">{pub_repos}</text>
  <text x="342" y="109" text-anchor="middle" fill="#a9b1d6" font-family="ui-sans-serif, system-ui, sans-serif" font-size="9.5">REPOS</text>
"""
    return svg_wrap(400, 175, f"{USERNAME} GitHub Stats", body)


def make_langs_card(lang_totals: dict) -> str:
    items = sorted(lang_totals.items(), key=lambda kv: kv[1], reverse=True)[:6]
    total = sum(v for _, v in items) or 1
    bar_x = 20.0
    bar_w = 340.0
    bar_svg = []
    for i, (lang, val) in enumerate(items):
        seg = max(2.0, bar_w * (val / total))
        if i == len(items) - 1:
            seg = max(2.0, 20.0 + bar_w - bar_x)
        col = LANG_COLORS.get(lang, "#70a5fd")
        bar_svg.append(f'<rect x="{bar_x:.1f}" y="52" width="{seg:.1f}" height="10" fill="{col}"/>')
        bar_x += seg

    legend_svg = []
    for i, (lang, val) in enumerate(items):
        col = LANG_COLORS.get(lang, "#70a5fd")
        pct = (val / total) * 100.0
        cx = 24 if i % 2 == 0 else 202
        cy = 88 + (i // 2) * 26
        legend_svg.append(
            f'<circle cx="{cx}" cy="{cy - 4}" r="4.5" fill="{col}"/>'
            f'<text x="{cx + 12}" y="{cy}" fill="#c0caf5" font-family="ui-sans-serif, system-ui, -apple-system, Segoe UI, sans-serif" font-size="12">{html.escape(lang)}</text>'
            f'<text x="{cx + 158}" y="{cy}" text-anchor="end" fill="#a9b1d6" font-family="ui-monospace, SFMono-Regular, monospace" font-size="11.5">{pct:.1f}%</text>'
        )

    body = f"""
  <text x="20" y="30" fill="#70a5fd" font-family="ui-sans-serif, system-ui, -apple-system, Segoe UI, sans-serif" font-size="15" font-weight="700">Most Used Languages</text>
  <line x1="20" y1="40" x2="360" y2="40" stroke="#2f354f" stroke-width="1"/>
  <clipPath id="langBar"><rect x="20" y="52" width="340" height="10" rx="5"/></clipPath>
  <g clip-path="url(#langBar)">{''.join(bar_svg)}</g>
  {''.join(legend_svg)}
"""
    return svg_wrap(380, 175, f"{USERNAME} Most Used Languages", body)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    user = gh_get(f"/users/{USERNAME}")
    repos = gh_get(f"/users/{USERNAME}/repos?type=owner&per_page=100")
    public_repos = [r for r in repos if not r.get("private") and not r.get("fork")]
    by_name = {r["name"]: r for r in public_repos}

    lang_totals: dict[str, int] = {}
    for repo in public_repos:
        langs = gh_get(f"/repos/{USERNAME}/{repo['name']}/languages")
        for k, v in langs.items():
            lang_totals[k] = lang_totals.get(k, 0) + int(v)

    for repo_name, out_file in FEATURED_REPOS:
        if repo_name in by_name:
            with open(os.path.join(OUT_DIR, out_file), "w", encoding="utf-8") as f:
                f.write(make_pin_card(by_name[repo_name]))

    with open(os.path.join(OUT_DIR, "github-stats.svg"), "w", encoding="utf-8") as f:
        f.write(make_stats_card(user, public_repos))

    with open(os.path.join(OUT_DIR, "top-langs.svg"), "w", encoding="utf-8") as f:
        f.write(make_langs_card(lang_totals))

    print(f"Generated cards in {OUT_DIR}/ for {len(public_repos)} public repos; languages={list(lang_totals.keys())}")


if __name__ == "__main__":
    main()
