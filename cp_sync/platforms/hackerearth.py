# Copyright (c) 2018-2026 eAbhiSoft — Abhinav Jha (aBITnav)
# Licensed under the eAbhiSoft Public License v1.0 (EASL-1.0)
# SPDX-License-Identifier: LicenseRef-EASL-1.0
# https://eabhisoft.github.io/eAbhiSoft/license.html

"""HackerEarth AJAX feed & authenticated submission-key iframe extractor."""
import html
import json
import os
import re
import time
import urllib.parse
from cp_sync.core import ext_for_lang, http_get, sanitize, save_state


def _extract_track(href: str) -> str:
    m = re.search(r"/practice/([^/]+)/([^/]+)/", href)
    if m:
        return sanitize(f"{m.group(1)}-{m.group(2)}")
    m2 = re.search(r"/challenges/[^/]+/([^/]+)/", href)
    if m2:
        return sanitize(m2.group(1))
    return "practice"


def sync_hackerearth(handle: str, target_repo: str, state: dict, delay: float = 0.45) -> int:
    ajax_hdrs = {
        "X-Requested-With": "XMLHttpRequest",
        "Referer": f"https://www.hackerearth.com/submissions/{handle}/",
    }
    collected = {}
    for page in range(1, 30):
        url = f"https://www.hackerearth.com/AJAX/feed/newsfeed/submission/user/{urllib.parse.quote(handle)}/?result=AC&page={page}"
        data = json.loads(http_get(url, headers=ajax_hdrs))
        rows = re.findall(r'<tr[^>]*id="submission-row-(\d+)"[^>]*>(.*?)</tr>', data.get("data", ""), re.S)
        if not rows:
            break
        for sid, row in rows:
            pm = re.search(r'<td class="medium-col tool-tip" title="([^"]+)">\s*<a href="([^"]+)"', row)
            tm = re.search(r'data-livestamp="(\d+)"', row)
            lm = re.search(r'<td class="medium-col">([^<]+)</td>\s*<td class="medium-col">\s*<a href="/submission/', row, re.S)
            if not (pm and tm):
                continue
            title = html.unescape(pm.group(1)).strip()
            href = pm.group(2).strip()
            ts = int(tm.group(1))
            slug = sanitize(href.rstrip("/").split("/")[-1] or title)
            track = _extract_track(href)
            key = f"hackerearth:{slug}"
            if key not in collected:
                collected[key] = {
                    "key": key, "platform": "HackerEarth", "problem_id": slug, "title": title,
                    "url": "https://www.hackerearth.com" + href if href.startswith("/") else href,
                    "submission_id": sid, "language": lm.group(1).strip() if lm else "C++17",
                    "timestamp": ts, "track": track, "tags": [track],
                }
            elif ts < collected[key]["timestamp"]:
                collected[key]["timestamp"] = ts
        time.sleep(0.25)

    cookie = os.environ.get("HE_COOKIE", "").strip()
    if not cookie:
        state["stats"]["hackerearth"] = {"unique_solved": len(collected)}
        save_state(target_repo, state)
        print(f"[HackerEarth] Found {len(collected)} unique AC problems. Set HE_COOKIE (lordoftherings cookie) to download source code.")
        return 0

    auth_hdrs = {"Cookie": f"lordoftherings={cookie}", "Referer": f"https://www.hackerearth.com/submissions/{handle}/"}
    saved = 0
    for key, rec in sorted(collected.items(), key=lambda kv: kv[1]["timestamp"]):
        existing = state["submissions"].get(key)
        if existing and existing.get("downloaded") and existing.get("rel_path") and os.path.exists(os.path.join(target_repo, existing["rel_path"])):
            continue
        try:
            sub_html = http_get(f"https://www.hackerearth.com/submission/{rec['submission_id']}/", headers=auth_hdrs)
            km = re.search(r"/submission/key/([a-f0-9]+)/", sub_html)
            if not km:
                continue
            iframe = http_get(f"https://www.hackerearth.com/submission/key/{km.group(1)}/", headers=auth_hdrs)
            pre = re.search(r"<pre[^>]*>(.*?)</pre>", iframe, re.S)
            code = html.unescape(pre.group(1)) if pre else ""
            if code.strip():
                rel = os.path.join("hackerearth", rec["track"], f"{rec['problem_id']}.{ext_for_lang(rec['language'])}")
                full = os.path.join(target_repo, rel)
                os.makedirs(os.path.dirname(full), exist_ok=True)
                with open(full, "w") as out:
                    out.write(code.replace("\r\n", "\n").rstrip() + "\n")
                rec.update({"rel_path": rel, "downloaded": True})
                state["submissions"][key] = rec
                saved += 1
                if saved % 15 == 0:
                    save_state(target_repo, state)
        except Exception as e:
            print(f"  [HackerEarth] skip {rec['title']}: {e}")
        time.sleep(delay)

    he_cnt = sum(1 for r in state["submissions"].values() if r.get("platform") == "HackerEarth" and r.get("downloaded"))
    state["stats"]["hackerearth"] = {"unique_solved": max(he_cnt, len(collected))}
    save_state(target_repo, state)
    print(f"[HackerEarth] Saved {saved} new solutions (total synced: {he_cnt}).")
    return saved
