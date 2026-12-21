# Copyright (c) 2018-2026 eAbhiSoft — Abhinav Jha (aBITnav)
# Licensed under the eAbhiSoft Public License v1.0 (EASL-1.0)
# SPDX-License-Identifier: LicenseRef-EASL-1.0
# https://eabhisoft.github.io/eAbhiSoft/license.html

"""AtCoder (Kenkoooo) public API stats & submission metadata extractor."""
import json
import urllib.parse
from cp_sync.core import http_get, save_state


def sync_atcoder(handle: str, target_repo: str, state: dict) -> dict:
    url = f"https://kenkoooo.com/atcoder/atcoder-api/v3/user/submissions?user={urllib.parse.quote(handle)}&from_second=0"
    subs = json.loads(http_get(url))
    ac = [s for s in subs if s.get("result") == "AC"]
    uniq = {s["problem_id"] for s in ac}
    info = {
        "unique_solved": len(uniq),
        "ac_submissions": len(ac),
        "latest_ts": max((s["epoch_second"] for s in ac), default=0),
    }
    state["stats"]["atcoder"] = info
    save_state(target_repo, state)
    print(f"[AtCoder] {info['unique_solved']} unique solved")
    return info
