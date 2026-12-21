# Copyright (c) 2018-2026 eAbhiSoft — Abhinav Jha (aBITnav)
# Licensed under the eAbhiSoft Public License v1.0 (EASL-1.0)
# SPDX-License-Identifier: LicenseRef-EASL-1.0
# https://eabhisoft.github.io/eAbhiSoft/license.html

"""Codeforces public API stats & submission metadata extractor."""
import json
import urllib.parse
from cp_sync.core import http_get, save_state


def sync_codeforces(handle: str, target_repo: str, state: dict) -> dict:
    url = f"https://codeforces.com/api/user.status?handle={urllib.parse.quote(handle)}&from=1&count=5000"
    data = json.loads(http_get(url))
    if data.get("status") != "OK":
        return {}
    ac = [s for s in data["result"] if s.get("verdict") == "OK"]
    uniq = {(s["problem"].get("contestId"), s["problem"].get("index")) for s in ac}
    ratings = [s["problem"].get("rating") for s in ac if s["problem"].get("rating")]
    info = {
        "unique_solved": len(uniq),
        "ac_submissions": len(ac),
        "max_problem_rating": max(ratings) if ratings else 0,
        "latest_ts": max((s["creationTimeSeconds"] for s in ac), default=0),
    }
    state["stats"]["codeforces"] = info
    save_state(target_repo, state)
    print(f"[Codeforces] {info['unique_solved']} unique solved (max rating {info['max_problem_rating']})")
    return info
