# `cp-sync` — Multi-Platform Competitive Programming Extractor & Agentic Backdater

[![License: eAbhiSoft EASL-1.0](https://img.shields.io/badge/License-eAbhiSoft_EASL--1.0-6366f1?style=flat-square)](https://eabhisoft.github.io/eAbhiSoft/license.html)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](./pyproject.toml)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-0%20(stdlib%20only)-3fb950)](./pyproject.toml)
[![Agentic Ready](https://img.shields.io/badge/Agentic-AGENTS.md%20%2B%20llms.txt-bc8cff)](./AGENTS.md)

A **zero-dependency Python CLI** and **agentic workflow** that extracts accepted solutions across **6 competitive programming platforms**—preserving every submission's **exact original timestamp** (`GIT_AUTHOR_DATE` + `GIT_COMMITTER_DATE`) and generating a self-hosted dark-mode SVG stats dashboard.

> **Live Showcase Archive Powered by `cp-sync`:** See **[`aBITnav/competitive-programming`](https://github.com/aBITnav/competitive-programming)** (**2,300+ solved problems** backdated across Codeforces, LeetCode, HackerRank, AtCoder, HackerEarth, and CodeChef).

---

## Why I Built This (The Evolution Story)

1. **2018–2020 (Manual Archiving):** I started in college at IIT (ISM) Dhanbad by manually copying notable C++ solutions into GitHub folders. Once weekly contest volume picked up across multiple judges, manual archiving broke down and hundreds of accepted submissions stayed scattered across platforms.
2. **2021 (First Automation with Harwest):** I used Harwest to archive my first 796 Codeforces & AtCoder solutions, which proved how valuable a unified Git history is—but left **LeetCode (800+)**, **HackerRank (319)**, **HackerEarth (86)**, and **CodeChef** uncovered.
3. **2025–2026 (`cp-sync` — Cookie-Authenticated Multi-Judge Engine):** I engineered a clean, resumable, rate-limit-aware Python extractor supporting all 6 judges (using LeetCode's official GraphQL API, HackerRank's track REST API, HackerEarth's AJAX + `lordoftherings` key iframe, and CodeChef's plaintext endpoint) with exact chronological Git backdating.
4. **2026 (Agentic Workflow & Clean Architecture):** Split the **tool** ([`aBITnav/cp-sync`](https://github.com/eAbhiSoft/cp-sync)) from the **submissions data** ([`aBITnav/competitive-programming`](https://github.com/aBITnav/competitive-programming)), adding [`AGENTS.md`](./AGENTS.md), [`llms.txt`](./llms.txt), self-hosted SVG stats rendering, and GitHub Actions automation.

*Read the full timeline in [`docs/HISTORY.md`](./docs/HISTORY.md).*

---

## Architecture

```mermaid
flowchart LR
    subgraph Judges["6 Online Judges"]
        CF["Codeforces API"]
        AC["AtCoder / Kenkoooo"]
        LC["LeetCode GraphQL
(LEETCODE_SESSION)"]
        HR["HackerRank REST
(_hrank_session)"]
        HE["HackerEarth AJAX + Key
(lordoftherings)"]
        CC["CodeChef Feed
(Public)"]
    end

    subgraph Engine["cp-sync (Zero-Dep Python Stdlib)"]
        EXT["Platform Extractors
(429 Exponential Backoff)"]
        CHK[".cp_sync_state.json
(Resumable Checkpoints)"]
        GIT["Chronological Git Backdater
(GIT_AUTHOR_DATE + COMMITTER_DATE)"]
        SVG["6-Platform Dark-Mode
SVG Stats Generator"]
    end

    Judges --> EXT --> CHK
    CHK --> GIT --> REPO["Target Submissions Repo
(e.g. aBITnav/competitive-programming)"]
    CHK --> SVG --> REPO
```

---

## Supported Platforms

| Platform | Auth Needed for Source? | Mechanism | Rate-Limit Strategy | Output Layout |
| :--- | :---: | :--- | :--- | :--- |
| **LeetCode** | Cookie (`LEETCODE_SESSION` + `csrftoken`) | Official `/graphql` (`submissionList` + batched `submissionDetails`) | 10/batch paced under 60/min quota + retry | `leetcode/<id>-<slug>/solution.<ext>` |
| **HackerRank** | Cookie (`_hrank_session`) | `/rest/contests/master/submissions/` + per-submission detail | Exponential HTTP 429 backoff + checkpointing | `hackerrank/<track>/<slug>.<ext>` |
| **HackerEarth** | Cookie (`lordoftherings`) | Public AJAX feed (`data-livestamp`) + `/submission/key/<hash>/` | Throttled requests + 429 backoff | `hackerearth/<track>/<slug>.<ext>` |
| **CodeChef** | **None (Public)** | `/recent/user` + `/viewplaintext/<id>` (IST → UTC) | 2s spacing + 429 exponential backoff | `codechef/<contest>/<problem>.<ext>` |
| **Codeforces** | **None (Public)** | Official `user.status` REST API | Single batch stats + metadata refresh | `codeforces/<contest>/<index>.<ext>` |
| **AtCoder** | **None (Public)** | Kenkoooo v3 submissions API | Single batch stats + metadata refresh | `atcoder/<contest>/<problem>.<ext>` |

---

## Quick Start

### 1. Clone or Install (Zero Third-Party Dependencies!)
```bash
git clone https://github.com/eAbhiSoft/cp-sync.git
cd cp-sync
python3 -m unittest discover -s tests -v
```

### 2. Preview Backdated Commits Safely (`--dry-run`)
```bash
python3 -m cp_sync.cli \
  --target /path/to/competitive-programming \
  --platforms codeforces,atcoder,codechef \
  --dry-run
```

### 3. Run Full Authenticated Sync (Cookies Kept Strictly in Memory)
```bash
export LEETCODE_SESSION="<from DevTools -> leetcode.com>"
export LEETCODE_CSRF_TOKEN="<from DevTools -> leetcode.com>"
export HRANK_SESSION="<from DevTools -> hackerrank.com>"
export HE_COOKIE="<lordoftherings cookie -> hackerearth.com>"

python3 -m cp_sync.cli \
  --target /path/to/competitive-programming \
  --render-svg
```

### 4. Hands-Free Weekly Sync via GitHub Actions
Drop [`docs/ci/sync-cp.yml`](./docs/ci/sync-cp.yml) into `.github/workflows/sync-cp.yml` inside your submissions repository and add your cookies under **Settings → Secrets and variables → Actions**.

---

## Agentic Integration
`cp-sync` ships with [`AGENTS.md`](./AGENTS.md) and [`llms.txt`](./llms.txt) so AI coding agents can:
- Run safe `--dry-run` inspections before writing commits,
- Resume interrupted multi-hundred-problem backfills from `.cp_sync_state.json`,
- Keep session cookies out of Git history and preserve original submission dates across PRs.

---

## License & Copyright

[![License: eAbhiSoft EASL-1.0](https://img.shields.io/badge/License-eAbhiSoft_EASL--1.0-6366f1?style=flat-square)](https://eabhisoft.github.io/eAbhiSoft/license.html)

**Copyright © 2018–2026 [eAbhiSoft](https://eabhisoft.github.io/eAbhiSoft/) — Founded by [Abhinav Jha (`aBITnav`)](https://github.com/aBITnav)**

This project is an official artifact under the **eAbhiSoft** umbrella, licensed under the **[eAbhiSoft Public License v1.0 (`EASL-1.0`)](LICENSE)** (`LicenseRef-EASL-1.0`) — see [COPYRIGHT.md](COPYRIGHT.md), [NOTICE](NOTICE), and the [Interactive License Portal](https://eabhisoft.github.io/eAbhiSoft/license.html).
