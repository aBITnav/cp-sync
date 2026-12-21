# Copyright (c) 2018-2026 eAbhiSoft — Abhinav Jha (aBITnav)
# Licensed under the eAbhiSoft Public License v1.0 (EASL-1.0)
# SPDX-License-Identifier: LicenseRef-EASL-1.0
# https://eabhisoft.github.io/eAbhiSoft/license.html

"""LeetCode official GraphQL extractor (submissionList + paced batched submissionDetails)."""
import os
import time
import urllib.error
from cp_sync.core import ext_for_lang, http_post_json, sanitize, save_state


def fetch_public_stats(username: str) -> dict:
    payload = {
        "query": """
        query getUserProfile($username: String!) {
          matchedUser(username: $username) {
            submitStats: submitStatsGlobal {
              acSubmissionNum { difficulty count }
            }
          }
        }
        """,
        "variables": {"username": username},
    }
    res = http_post_json("https://leetcode.com/graphql", payload, headers={"Referer": "https://leetcode.com"})
    nums = res["data"]["matchedUser"]["submitStats"]["acSubmissionNum"]
    return {item["difficulty"]: item["count"] for item in nums}


def sync_leetcode(username: str, target_repo: str, state: dict, limit_batches=None, delay: float = 0.55) -> int:
    try:
        pub = fetch_public_stats(username)
        state["stats"]["leetcode"] = pub
        save_state(target_repo, state)
        print(f"[LeetCode] Public stats for '{username}': {pub}")
    except Exception as e:
        print(f"[LeetCode] Public stats failed: {e}")

    session = os.environ.get("LEETCODE_SESSION", "").strip()
    csrf = os.environ.get("LEETCODE_CSRF_TOKEN", "").strip()
    if not session or not csrf:
        print("[LeetCode] Set LEETCODE_SESSION and LEETCODE_CSRF_TOKEN to download submission source code.")
        return 0

    headers = {
        "Cookie": f"LEETCODE_SESSION={session}; csrftoken={csrf}",
        "x-csrftoken": csrf,
        "Referer": "https://leetcode.com/submissions/",
        "Origin": "https://leetcode.com",
    }

    list_query = """
    query submissionList($offset: Int!, $limit: Int!) {
      submissionList(offset: $offset, limit: $limit) {
        hasNext
        submissions { id title titleSlug statusDisplay lang timestamp }
      }
    }
    """
    offset, batch, collected = 0, 0, {}
    while True:
        if limit_batches is not None and batch >= limit_batches:
            break
        res = http_post_json("https://leetcode.com/graphql",
                             {"query": list_query, "variables": {"offset": offset, "limit": 20}},
                             headers=headers)
        sl = (res.get("data") or {}).get("submissionList") or {}
        subs = sl.get("submissions") or []
        if not subs:
            break
        for s in subs:
            if s.get("statusDisplay") != "Accepted":
                continue
            slug = s.get("titleSlug")
            ts = int(s.get("timestamp", 0))
            key = f"leetcode:{slug}"
            if key not in collected:
                collected[key] = {
                    "key": key, "platform": "LeetCode", "problem_id": slug,
                    "title": s.get("title", slug), "url": f"https://leetcode.com/problems/{slug}/",
                    "submission_id": str(s["id"]), "language": s.get("lang", "cpp"), "timestamp": ts,
                }
            elif ts < collected[key]["timestamp"]:
                collected[key]["timestamp"] = ts
        offset += len(subs)
        batch += 1
        if not sl.get("hasNext"):
            break
        time.sleep(delay)

    for key, rec in collected.items():
        existing = state["submissions"].get(key)
        if not existing:
            rec["downloaded"] = False
            state["submissions"][key] = rec
        elif rec["timestamp"] < existing.get("timestamp", rec["timestamp"]):
            existing["timestamp"] = rec["timestamp"]
    save_state(target_repo, state)

    to_fetch = [
        (k, r) for k, r in sorted(state["submissions"].items(), key=lambda kv: kv[1].get("timestamp", 0))
        if r.get("platform") == "LeetCode" and not (r.get("downloaded") and r.get("rel_path") and os.path.exists(os.path.join(target_repo, r["rel_path"])))
    ]
    print(f"[LeetCode] Downloading {len(to_fetch)} remaining solutions (10/batch, paced for 60/min limit)...")
    saved = 0
    for start in range(0, len(to_fetch), 10):
        chunk = to_fetch[start: start + 10]
        parts = [
            f"s{i}: submissionDetails(submissionId: {int(r['submission_id'])}) "
            "{ code timestamp lang { name } question { questionFrontendId title titleSlug difficulty topicTags { name } } }"
            for i, (_, r) in enumerate(chunk)
        ]
        query = "query { " + " ".join(parts) + " }"
        data_map = {}
        for attempt in range(5):
            try:
                res = http_post_json("https://leetcode.com/graphql", {"query": query}, headers=headers, timeout=30)
                dm = (res or {}).get("data") or {}
                if any(dm.get(f"s{i}") and dm[f"s{i}"].get("code") for i in range(len(chunk))):
                    data_map = dm
                    break
                time.sleep(25 + attempt * 15)
            except urllib.error.HTTPError:
                time.sleep(20 * (attempt + 1))
        for i, (key, rec) in enumerate(chunk):
            det = data_map.get(f"s{i}")
            if not det or not det.get("code"):
                continue
            q = det.get("question") or {}
            fid = str(q.get("questionFrontendId") or "0").zfill(4)
            lang = (det.get("lang") or {}).get("name") or rec["language"]
            rel = os.path.join("leetcode", f"{fid}-{sanitize(rec['problem_id'])}", f"solution.{ext_for_lang(lang)}")
            full = os.path.join(target_repo, rel)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w") as out:
                out.write(det["code"].replace("\r\n", "\n").rstrip() + "\n")
            rec.update({
                "frontend_id": fid, "title": q.get("title") or rec["title"],
                "difficulty": q.get("difficulty") or "Unknown",
                "tags": [t["name"] for t in (q.get("topicTags") or [])],
                "language": lang, "rel_path": rel, "downloaded": True,
            })
            state["submissions"][key] = rec
            saved += 1
        save_state(target_repo, state)
        time.sleep(11.0)
    print(f"[LeetCode] Saved {saved} new solutions.")
    return saved
