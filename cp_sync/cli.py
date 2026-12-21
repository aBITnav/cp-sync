# Copyright (c) 2018-2026 eAbhiSoft — Abhinav Jha (aBITnav)
# Licensed under the eAbhiSoft Public License v1.0 (EASL-1.0)
# SPDX-License-Identifier: LicenseRef-EASL-1.0
# https://eabhisoft.github.io/eAbhiSoft/license.html

"""Unified CLI entrypoint for cp-sync."""
import argparse
import os
from cp_sync.core import commit_backdated, load_state
from cp_sync.platforms.atcoder import sync_atcoder
from cp_sync.platforms.codechef import sync_codechef
from cp_sync.platforms.codeforces import sync_codeforces
from cp_sync.platforms.hackerearth import sync_hackerearth
from cp_sync.platforms.hackerrank import sync_hackerrank
from cp_sync.platforms.leetcode import sync_leetcode
from cp_sync.stats_svg import write_svg


def main():
    ap = argparse.ArgumentParser(
        prog="cp-sync",
        description="Extract & historically backdate competitive programming solutions across 6 online judges.",
    )
    ap.add_argument("--target", default=os.environ.get("TARGET_REPO", "."), help="Path to target solutions Git repository")
    ap.add_argument("--handle", default=os.environ.get("CP_HANDLE", "abitnav"), help="Default handle across judges")
    ap.add_argument(
        "--platforms",
        default="codeforces,atcoder,leetcode,codechef,hackerrank,hackerearth",
        help="Comma-separated platforms to sync",
    )
    ap.add_argument("--no-git", action="store_true", help="Download files & update state without running git commits")
    ap.add_argument("--dry-run", action="store_true", help="Preview chronological backdated commits without modifying git")
    ap.add_argument("--render-svg", action="store_true", help="Regenerate assets/cp_stats.svg in the target repo")
    args = ap.parse_args()

    target = os.path.abspath(args.target)
    state = load_state(target)
    plats = {p.strip().lower() for p in args.platforms.split(",") if p.strip()}

    if "codeforces" in plats:
        sync_codeforces(os.environ.get("CF_HANDLE", args.handle), target, state)
    if "atcoder" in plats:
        sync_atcoder(os.environ.get("ATCODER_HANDLE", args.handle), target, state)
    if "leetcode" in plats:
        sync_leetcode(os.environ.get("LEETCODE_HANDLE", args.handle), target, state)
    if "codechef" in plats:
        sync_codechef(os.environ.get("CODECHEF_HANDLE", args.handle), target, state)
    if "hackerrank" in plats:
        sync_hackerrank(os.environ.get("HRANK_HANDLE", args.handle), target, state)
    if "hackerearth" in plats:
        sync_hackerearth(os.environ.get("HE_HANDLE", args.handle), target, state)

    if not args.no_git:
        commit_backdated(target, state, dry_run=args.dry_run)
    if args.render_svg:
        out = write_svg(target, state.get("stats", {}), handle=args.handle)
        print(f"[SVG] Wrote {out}")


if __name__ == "__main__":
    main()
