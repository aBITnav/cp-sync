# Agentic Workflow Guide (`cp-sync`)

This repository is designed to be operated safely by both humans and **AI coding agents** (Antigravity, Claude Code, Codex, GitHub Copilot Workspace, etc.).

## Golden Security Rules for Agents
1. **Never write session cookies to disk or Git.** Pass `LEETCODE_SESSION`, `LEETCODE_CSRF_TOKEN`, `HRANK_SESSION`, and `HE_COOKIE` strictly via ephemeral process environment variables.
2. **Never bypass anti-bot/CAPTCHA gates.** Use only the official/documented endpoints implemented in `cp_sync/platforms/` (e.g., LeetCode `/graphql` instead of Cloudflare-challenged REST endpoints).
3. **Always preserve historical timestamps.** When committing or rebasing synced solutions, preserve `GIT_AUTHOR_DATE` and `GIT_COMMITTER_DATE`, and remind the user to merge PRs with **Create a merge commit** or **Rebase and merge** (never *Squash and merge*).

## Standard Agent Runbook
```bash
# 1. Verify tests pass before running
python3 -m unittest discover -s tests -v

# 2. Preview pending backdated commits safely (zero git mutations)
python3 -m cp_sync.cli --target /path/to/competitive-programming --platforms codeforces,atcoder,codechef --dry-run

# 3. Run authenticated incremental sync (pass cookies strictly via env vars)
LEETCODE_SESSION="..." LEETCODE_CSRF_TOKEN="..." HRANK_SESSION="..." HE_COOKIE="..." \
  python3 -m cp_sync.cli --target /path/to/competitive-programming --render-svg
```
