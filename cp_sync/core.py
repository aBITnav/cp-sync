# Copyright (c) 2018-2026 eAbhiSoft — Abhinav Jha (aBITnav)
# Licensed under the eAbhiSoft Public License v1.0 (EASL-1.0)
# SPDX-License-Identifier: LicenseRef-EASL-1.0
# https://eabhisoft.github.io/eAbhiSoft/license.html

"""Shared HTTP client (with 429 exponential backoff), state checkpointing, and backdated Git committer."""
import datetime as dt
import json
import os
import re
import subprocess
import time
import urllib.error
import urllib.request

UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
)

LANG_EXT = {
    "cpp": "cpp", "cpp14": "cpp", "cpp20": "cpp", "c++": "cpp", "c++14": "cpp",
    "c++17": "cpp", "c++ 17": "cpp", "gnu c++17": "cpp", "gnu c++14": "cpp",
    "c": "c",
    "python": "py", "python3": "py", "pypy": "py", "pypy3": "py", "pyth": "py", "pyth 3": "py",
    "java": "java", "java8": "java", "java15": "java",
    "javascript": "js", "nodejs": "js", "typescript": "ts",
    "golang": "go", "go": "go", "rust": "rs", "kotlin": "kt", "swift": "swift", "ruby": "rb",
    "mysql": "sql", "mssql": "sql", "oracle": "sql", "oraclesql": "sql", "tsql": "sql", "db2": "sql",
    "bash": "sh",
}


def sanitize(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", (name or "")).strip("-").lower() or "problem"


def ext_for_lang(lang: str) -> str:
    key = (lang or "").strip().lower()
    if key in LANG_EXT:
        return LANG_EXT[key]
    if "c++" in key or key.startswith("cpp"):
        return "cpp"
    if "py" in key:
        return "py"
    if "java" in key and "script" not in key:
        return "java"
    if "sql" in key:
        return "sql"
    return "txt"


def http_get(url: str, headers=None, timeout=20, retries=3) -> str:
    hdrs = {"User-Agent": UA}
    if headers:
        hdrs.update(headers)
    for attempt in range(retries + 1):
        if attempt > 0:
            time.sleep(min(30, 4 * (2 ** (attempt - 1))))
        try:
            req = urllib.request.Request(url, headers=hdrs)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as e:
            if e.code in (429, 502, 503) and attempt < retries:
                continue
            raise
    return ""


def http_post_json(url: str, payload: dict, headers=None, timeout=25, retries=3) -> dict:
    hdrs = {"User-Agent": UA, "Content-Type": "application/json"}
    if headers:
        hdrs.update(headers)
    data = json.dumps(payload).encode("utf-8")
    for attempt in range(retries + 1):
        if attempt > 0:
            time.sleep(min(30, 5 * (2 ** (attempt - 1))))
        try:
            req = urllib.request.Request(url, data=data, headers=hdrs)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8", errors="replace"))
        except urllib.error.HTTPError as e:
            if e.code in (429, 502, 503) and attempt < retries:
                continue
            raise
    return {}


def state_path_for(target_repo: str) -> str:
    return os.path.join(target_repo, ".cp_sync_state.json")


def load_state(target_repo: str) -> dict:
    p = state_path_for(target_repo)
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return {"submissions": {}, "stats": {}}


def save_state(target_repo: str, state: dict) -> None:
    os.makedirs(target_repo, exist_ok=True)
    with open(state_path_for(target_repo), "w") as f:
        json.dump(state, f, indent=2, sort_keys=True)


def commit_backdated(target_repo: str, state: dict, dry_run: bool = False) -> int:
    """Commit every newly downloaded solution in chronological order using its original submission timestamp."""
    pending = [
        rec for rec in state["submissions"].values()
        if rec.get("downloaded") and not rec.get("committed") and rec.get("rel_path")
        and os.path.exists(os.path.join(target_repo, rec["rel_path"]))
    ]
    pending.sort(key=lambda r: int(r.get("timestamp", 0)))
    print(f"[Git] {len(pending)} downloaded solutions queued for backdated commits.")
    if dry_run:
        for rec in pending[:15]:
            iso = dt.datetime.fromtimestamp(int(rec["timestamp"]), tz=dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
            print(f"  [dry-run] {iso} -> {rec['rel_path']}  ([{rec['platform']}] {rec['title']})")
        if len(pending) > 15:
            print(f"  ... and {len(pending) - 15} more")
        return 0

    committed = 0
    for rec in pending:
        rel = rec["rel_path"]
        ts = int(rec["timestamp"])
        git_date = f"{ts} +0000"
        msg = f"Add [{rec['platform']}] {rec['title']} ({rec.get('language', 'code')})"
        env = os.environ.copy()
        env["GIT_AUTHOR_DATE"] = git_date
        env["GIT_COMMITTER_DATE"] = git_date
        subprocess.run(["git", "add", rel], cwd=target_repo, check=True)
        diff = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=target_repo)
        if diff.returncode != 0:
            subprocess.run(["git", "commit", "-q", "-m", msg], cwd=target_repo, env=env, check=True)
            committed += 1
        rec["committed"] = True
        if committed and committed % 50 == 0:
            save_state(target_repo, state)
            print(f"  [Git] Committed {committed}/{len(pending)} backdated solutions...")
    save_state(target_repo, state)
    print(f"[Git] Committed {committed} backdated solutions.")
    return committed
