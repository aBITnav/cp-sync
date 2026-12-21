# Copyright (c) 2018-2026 eAbhiSoft — Abhinav Jha (aBITnav)
# Licensed under the eAbhiSoft Public License v1.0 (EASL-1.0)
# SPDX-License-Identifier: LicenseRef-EASL-1.0
# https://eabhisoft.github.io/eAbhiSoft/license.html

"""CodeChef public submission history & plaintext source extractor with 429 backoff."""
import datetime as dt
import html
import json
import os
import re
import time
import urllib.parse
from cp_sync.core import ext_for_lang, http_get, sanitize, save_state


def parse_codechef_time(raw: str) -> int:
    ist = dt.timezone(dt.timedelta(hours=5, minutes=30))
    for fmt in ("%I:%M %p %d/%m/%y", "%I:%M %p %d/%m/%Y"):
        try:
            return int(dt.datetime.strptime(raw.strip(), fmt).replace(tzinfo=ist).timestamp())
        except ValueError:
            continue
    return int(time.time())


def sync_codechef(handle: str, target_repo: str, state: dict, max_pages=None, delay: float = 2.0) -> int:
    page, total_pages, found = 0, 1, {}
    row_re = re.compile(r"<tr\s*>(.*?)</tr>", re.S)
    while page < total_pages and (max_pages is None or page < max_pages):
        url = f"https://www.codechef.com/recent/user?page={page}&user_handle={urllib.parse.quote(handle)}"
        try:
            data = json.loads(http_get(url))
        except Exception as e:
            print(f"  [CodeChef] page {page} failed: {e}")
            break
        total_pages = int(data.get("max_page") or 1)
        for row in row_re.findall(data.get("content", "")):
            if "title='accepted'" not in row and 'title="accepted"' not in row:
                continue
            tm = re.search(r"<span class='tooltiptext'>([^<]+)</span>", row)
            pm = re.search(r"href='/([^/]+)/problems/([^']+)'", row)
            if not pm:
                pm = re.search(r"href='/problems/([^']+)'", row)
                contest, pcode = ("PRACTICE", pm.group(1)) if pm else ("PRACTICE", None)
            else:
                contest, pcode = pm.group(1), pm.group(2)
            lm = re.search(r'<td\s+title=\'([^\']+)\'>[^<]*</td><td class="centered"', row)
            sm = re.search(r"/viewsolution/(\d+)", row)
            if not (tm and pcode and sm):
                continue
            ts = parse_codechef_time(tm.group(1))
            key = f"codechef:{contest}/{pcode}"
            if key not in found or ts < found[key]["timestamp"]:
                found[key] = {
                    "key": key, "platform": "CodeChef", "contest": contest, "problem_id": pcode,
                    "title": pcode,
                    "url": f"https://www.codechef.com/{contest}/problems/{pcode}" if contest != "PRACTICE" else f"https://www.codechef.com/problems/{pcode}",
                    "submission_id": sm.group(1), "language": lm.group(1) if lm else "C++",
                    "timestamp": ts, "tags": [contest],
                }
        page += 1
        time.sleep(0.5)

    saved = 0
    for key, rec in sorted(found.items(), key=lambda kv: kv[1]["timestamp"]):
        existing = state["submissions"].get(key)
        if existing and existing.get("downloaded") and existing.get("rel_path") and os.path.exists(os.path.join(target_repo, existing["rel_path"])):
            continue
        ext = ext_for_lang(rec["language"])
        rel = os.path.join("codechef", sanitize(rec["contest"]).upper(), f"{sanitize(rec['problem_id']).upper()}.{ext}")
        try:
            raw_html = http_get(f"https://www.codechef.com/viewplaintext/{rec['submission_id']}")
            pre = re.search(r"<pre[^>]*>(.*?)</pre>", raw_html, re.S | re.I)
            code = html.unescape(pre.group(1)) if pre else ""
            if code.strip():
                full = os.path.join(target_repo, rel)
                os.makedirs(os.path.dirname(full), exist_ok=True)
                with open(full, "w") as out:
                    out.write(code.replace("\r\n", "\n").rstrip() + "\n")
                rec.update({"rel_path": rel, "downloaded": True})
                state["submissions"][key] = rec
                saved += 1
        except Exception as e:
            print(f"  [CodeChef] skip {rec['problem_id']}: {e}")
        time.sleep(delay)

    cc_cnt = sum(1 for r in state["submissions"].values() if r.get("platform") == "CodeChef" and r.get("downloaded"))
    state["stats"]["codechef"] = {"unique_solved": max(cc_cnt, len(found))}
    save_state(target_repo, state)
    print(f"[CodeChef] Saved {saved} new solutions (total synced: {cc_cnt}).")
    return saved
