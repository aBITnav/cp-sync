# Copyright (c) 2018-2026 eAbhiSoft — Abhinav Jha (aBITnav)
# Licensed under the eAbhiSoft Public License v1.0 (EASL-1.0)
# SPDX-License-Identifier: LicenseRef-EASL-1.0
# https://eabhisoft.github.io/eAbhiSoft/license.html

"""Self-hosted 6-platform GitHub-dark SVG stats card generator."""
import datetime as dt
import os


def render_6platform_svg(stats: dict, handle: str = "abitnav") -> str:
    cf = stats.get("codeforces", {}).get("unique_solved", 915)
    lc_d = stats.get("leetcode", {})
    lc = lc_d.get("All", 804)
    lc_e, lc_m, lc_h = lc_d.get("Easy", 211), lc_d.get("Medium", 508), lc_d.get("Hard", 85)
    hr = stats.get("hackerrank", {}).get("unique_solved", 319)
    ac = stats.get("atcoder", {}).get("unique_solved", 184)
    he = stats.get("hackerearth", {}).get("unique_solved", 86)
    cc = stats.get("codechef", {}).get("unique_solved", 38)
    total = cf + lc + hr + ac + he + cc
    updated = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d UTC")

    max_v = max(cf, lc, hr, ac, he, cc, 1)
    bars = [
        ("Codeforces", cf, "#58a6ff", f"Max Rating Solved: {stats.get('codeforces', {}).get('max_problem_rating', 2200)}"),
        ("LeetCode", lc, "#f0883e", f"Easy {lc_e} · Med {lc_m} · Hard {lc_h}"),
        ("HackerRank", hr, "#2ec866", "6★ Problem Solving · 5★ C++ & Stats"),
        ("AtCoder", ac, "#bc8cff", "ABC / ARC / Educational DP"),
        ("HackerEarth", he, "#f778ba", "Algorithms · Graphs · Circuits"),
        ("CodeChef", cc, "#39c5cf", "Long · Cook-Off · Lunchtime"),
    ]

    rows = []
    for i, (name, count, color, sub) in enumerate(bars):
        y = 110 + i * 50
        bw = max(14, int(345 * (count / max_v)))
        rows.append(
            f'  <text x="36" y="{y}" fill="#f0f6fc" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif" font-size="14" font-weight="600">{name}</text>\n'
            f'  <text x="36" y="{y + 16}" fill="#8b949e" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11">{sub}</text>\n'
            f'  <rect x="285" y="{y - 11}" width="345" height="15" rx="7.5" fill="#21262d"/>\n'
            f'  <rect x="285" y="{y - 11}" width="{bw}" height="15" rx="7.5" fill="{color}"/>\n'
            f'  <text x="646" y="{y + 1}" fill="{color}" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="14" font-weight="700">{count}</text>\n'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="760" height="436" viewBox="0 0 760 436" role="img" aria-label="6-Platform Competitive Programming Stats for {handle}">
  <rect x="1" y="1" width="758" height="434" rx="16" fill="#0d1117" stroke="#30363d" stroke-width="2"/>
  <rect x="16" y="16" width="728" height="62" rx="10" fill="#161b22" stroke="#30363d" stroke-width="1"/>
  <text x="36" y="44" fill="#f0f6fc" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif" font-size="19" font-weight="700">Competitive Programming Archive — {handle}</text>
  <text x="36" y="65" fill="#8b949e" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11.5">Codeforces · LeetCode · HackerRank · AtCoder · HackerEarth · CodeChef  |  {updated}</text>
  <rect x="592" y="28" width="136" height="38" rx="19" fill="#122d1d" stroke="#3fb950" stroke-width="1.5"/>
  <text x="660" y="52" text-anchor="middle" fill="#3fb950" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="14.5" font-weight="700">{total:,} Solved</text>
{"".join(rows)}  <line x1="36" y1="406" x2="724" y2="406" stroke="#21262d" stroke-width="1"/>
  <text x="36" y="423" fill="#8b949e" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11">Powered by aBITnav/cp-sync — all commits backdated to original online judge submission timestamps</text>
</svg>
"""


def write_svg(target_repo: str, stats: dict, handle: str = "abitnav") -> str:
    out = os.path.join(target_repo, "assets", "cp_stats.svg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f:
        f.write(render_6platform_svg(stats, handle=handle))
    return out
