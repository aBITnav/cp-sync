# Evolution of `cp-sync` — From Manual Archiving to an Agentic Multi-Judge Pipeline

`cp-sync` didn't start as a polished 6-platform CLI—it grew organically over 8 years of competitive programming, ICPC prep, and interview practice across **2,300+ solved problems**.

---

## Phase 1 (2018 – 2020): Manual Copy-Paste & Fragmented Folders
- Early in college at **IIT (ISM) Dhanbad**, I manually saved C++ templates and standout solutions into standalone folders (such as [`aBITnav/Algorithms`](https://github.com/eAbhiSoft/Algorithms)).
- **The pain point:** Solving dozens of problems a week across Codeforces rounds, CodeChef Long/Cook-Off/Lunchtime contests, HackerRank tracks, and HackerEarth Circuits made manual copying unsustainable—hundreds of accepted solutions stayed trapped on individual online judge accounts with no unified search or Git history.

## Phase 2 (2021): First Automation Wave with Harwest (Codeforces & AtCoder)
- Adopted [`harwest-tool`](https://github.com/nileshsah/harwest-tool) to pull **796 historical Codeforces + AtCoder solutions** with original submission timestamps.
- **The gap:** As focus shifted to **LeetCode (800+ problems)**, **HackerRank (300+ challenges across 8 tracks)**, **HackerEarth (86 problems)**, and **CodeChef**, no single off-the-shelf tool cleanly supported all six judges with accurate backdating, track-level folder layouts, and resilient rate-limit handling.

## Phase 3 (2025 – 2026): Unified Cookie-Authenticated Multi-Judge Extractor
- Built a **zero-dependency Python stdlib** extraction engine (`cp-sync`) tailored to each judge's real-world API quirks:
  - **LeetCode:** Switched from Cloudflare-gated REST to the official `/graphql` API (`submissionList` + aliased 10-per-batch `submissionDetails` paced cleanly under LeetCode's 60/min quota).
  - **HackerRank:** Paginated `/rest/contests/master/submissions/` and resolved track-organized paths (`hackerrank/<track>/<slug>.<ext>`) with HTTP 429 exponential backoff.
  - **HackerEarth:** Combined the public AJAX submission feed (`data-livestamp`) with authenticated `lordoftherings` session cookie extraction of each submission's key iframe (`/submission/key/<hash>/`).
  - **CodeChef:** Public submission scraping + `/viewplaintext/<id>` with IST→UTC timestamp conversion and 429 retry-backoff.
  - **Codeforces & AtCoder:** Live public API stats refresh (max problem rating, unique solved counts) alongside preserved historical archives.
- Every commit stamps **both `GIT_AUTHOR_DATE` and `GIT_COMMITTER_DATE`** to the exact original solve timestamp, backed by resumable `.cp_sync_state.json` checkpointing.

## Phase 4 (2026): Agentic Workflow & Clean Repo Separation
- Separated the **reusable engineering tool** ([`aBITnav/cp-sync`](https://github.com/eAbhiSoft/cp-sync)) from the **pure solutions archive** ([`aBITnav/competitive-programming`](https://github.com/aBITnav/competitive-programming)).
- Added **`AGENTS.md`**, **`llms.txt`**, `--dry-run`, self-hosted dark-mode SVG stats rendering (`assets/cp_stats.svg`—eliminating flaky third-party Vercel stat card outages), and GitHub Actions automation so both developers and AI coding agents can operate incremental multi-judge backfills safely without ever committing session cookies.
