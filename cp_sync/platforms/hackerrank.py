# Copyright (c) 2018-2026 eAbhiSoft — Abhinav Jha (aBITnav)
# Licensed under the eAbhiSoft Public License v1.0 (EASL-1.0)
# SPDX-License-Identifier: LicenseRef-EASL-1.0
# https://eabhisoft.github.io/eAbhiSoft/license.html

"""HackerRank REST API extractor organized by track with 429 exponential backoff."""
import json
import os
import time
import urllib.parse
from cp_sync.core import ext_for_lang, http_get, sanitize, save_state


def sync_hackerrank(username: str, target_repo: str, state: dict, delay: float = 0.6) -> int:
    try:
        bdata = json.loads(http_get(f"https://www.hackerrank.com/rest/hackers/{urllib.parse.quote(username)}/badges",
                                    headers={"Accept": "application/json"}))
        badges = [
            {"name": m.get("badge_name"), "stars": m.get("stars", 0), "solved": m.get("solved", 0)}
            for m in bdata.get("models", []) if m.get("solved", 0) > 0
        ]
        state["stats"].setdefault("hackerrank", {})["badges"] = badges
        save_state(target_repo, state)
    except Exception as e:
        print(f"[HackerRank] Public badges failed: {e}")

    session = os.environ.get("HRANK_SESSION", "").strip()
    if not session:
        print("[HackerRank] Set HRANK_SESSION (_hrank_session cookie) to download accepted solutions.")
        return 0

    headers = {
        "Accept": "application/json",
        "Referer": "https://www.hackerrank.com/submissions/all",
        "Cookie": f"_hrank_session={session}",
    }
    offset, total, collected = 0, None, {}
    while total is None or offset < total:
        data = json.loads(http_get(f"https://www.hackerrank.com/rest/contests/master/submissions/?offset={offset}&limit=100", headers=headers))
        models = data.get("models") or []
        if total is None:
            total = int(data.get("total") or 0)
        if not models:
            break
        for m in models:
            if m.get("status") != "Accepted":
                continue
            ch = m.get("challenge") or {}
            slug = ch.get("slug") or m.get("slug")
            if not slug:
                continue
            ts = int(m.get("created_at") or 0)
            key = f"hackerrank:{slug}"
            if key not in collected:
                collected[key] = {
                    "key": key, "platform": "HackerRank", "problem_id": slug,
                    "title": ch.get("name") or slug, "url": f"https://www.hackerrank.com/challenges/{slug}/problem",
                    "submission_id": str(m["id"]), "language": m.get("language") or "cpp", "timestamp": ts,
                }
            elif ts < collected[key]["timestamp"]:
                collected[key]["timestamp"] = ts
        offset += len(models)
        time.sleep(0.3)

    saved = 0
    for key, rec in sorted(collected.items(), key=lambda kv: kv[1]["timestamp"]):
        existing = state["submissions"].get(key)
        if existing and existing.get("downloaded") and existing.get("rel_path") and os.path.exists(os.path.join(target_repo, existing["rel_path"])):
            continue
        url = f"https://www.hackerrank.com/rest/contests/master/challenges/{urllib.parse.quote(rec['problem_id'])}/submissions/{rec['submission_id']}"
        try:
            det = json.loads(http_get(url, headers=headers)).get("model") or {}
            if (det.get("code") or "").strip():
                track_obj = det.get("track") or {}
                track_slug = sanitize(track_obj.get("slug") or track_obj.get("name") or "general")
                lang = det.get("language") or rec["language"]
                rel = os.path.join("hackerrank", track_slug, f"{sanitize(rec['problem_id'])}.{ext_for_lang(lang)}")
                full = os.path.join(target_repo, rel)
                os.makedirs(os.path.dirname(full), exist_ok=True)
                with open(full, "w") as out:
                    out.write(det["code"].replace("\r\n", "\n").rstrip() + "\n")
                rec.update({
                    "language": lang, "track": track_obj.get("name") or track_slug,
                    "tags": [track_obj.get("name") or track_slug], "rel_path": rel, "downloaded": True,
                })
                state["submissions"][key] = rec
                saved += 1
                if saved % 25 == 0:
                    save_state(target_repo, state)
        except Exception as e:
            print(f"  [HackerRank] skip {rec['problem_id']}: {e}")
        time.sleep(delay)

    hr_cnt = sum(1 for r in state["submissions"].values() if r.get("platform") == "HackerRank" and r.get("downloaded"))
    state["stats"].setdefault("hackerrank", {})["unique_solved"] = max(hr_cnt, len(collected))
    save_state(target_repo, state)
    print(f"[HackerRank] Saved {saved} new solutions (total synced: {hr_cnt}).")
    return saved
