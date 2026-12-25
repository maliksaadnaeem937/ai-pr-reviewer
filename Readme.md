# AI Code Reviewer

![Local review preview with two reviewed files and one skipped file](review.png)

### Preview review coverage

Run `python preview.py example.json review.html` from `backend` and open the HTML file. The example uses fictional data. Substitute a saved graph summary to inspect real results without posting a comment. Files with missing patches or malformed model output count as skipped. Run `python -m unittest test_results` to test normalization and coverage totals.


Automated pull request reviewer built with FastAPI, LangGraph, and the GitHub MCP server. Polls a repo for open PRs, runs a multi-stage analysis pipeline (parallel data fetch → intent understanding → per-file review), and posts the results as a comment on the PR.

## How it works

1. **Poller** — background task checks `list_pull_requests` every 30s for the configured `OWNER`/`REPO`, tracks reviewed SHAs in memory, triggers a graph run when a PR is new or has new commits.
2. **Fetch (parallel)** — four nodes hit `pull_request_read` concurrently for PR metadata, changed files, commits, and existing reviews.
3. **Understand** — LLM (Gemini) summarizes what the PR does and why, using title, commit messages, and changed filenames.
4. **Plan** — builds the list of files to review.
5. **Review (fan-out)** — one LLM call per changed file, run concurrently via LangGraph's `Send`, each returning structured issues (severity + comment).
6. **Summarize** — merges all file reviews into one summary.
7. **Post** — formats the summary as markdown and posts it as a PR comment via `add_issue_comment`.

## Architecture

```
                    ┌─── fetch_pr_meta ────┐
                    ├─── fetch_pr_files ───┤
        START ──────┼─── fetch_pr_reviews ─┼──► understand_pr ──► create_plan
                    └─── fetch_pr_commits ─┘                          │
                                                                       ▼
                                                          ┌── review_single_file (file 1)
                                              fan-out ────┼── review_single_file (file 2)
                                                          └── review_single_file (file N)
                                                                       │
                                                                       ▼
                                                                  summarize ──► post_review ──► END
```

## Stack

- **FastAPI** — app + lifespan-managed MCP session
- **LangGraph** — orchestration, parallel fan-out/fan-in via `Send` and reducer-annotated state
- **GitHub MCP server** (`api.githubcopilot.com/mcp/`) — PR data + posting comments, via streamable HTTP + PAT
- **Gemini** (`langchain-google-genai`) — intent summarization and per-file review
- **Docker Compose** — containerized backend, single service

## Project structure

```
backend/
├── Dockerfile
├── requirements.txt
├── app/
│   ├── main.py                 # FastAPI app, lifespan (MCP connect, poller startup)
│   ├── core/
│   │   └── env_config.py       # settings (OWNER, REPO, GITHUB_PAT, GOOGLE_API_KEY, MODEL_NAME)
│   ├── services/
│   │   ├── mcp_client.py       # MCP session wrapper (connect/list_tools/call_tool)
│   │   └── pr_pooler.py        # background polling loop
│   ├── graph/
│   │   ├── state.py            # ReviewState (TypedDict + reducers)
│   │   ├── nodes.py            # graph node functions
│   │   └── graph.py            # StateGraph wiring
│   └── routers/
│       └── github.py           # /github/get-tools endpoint
docker-compose.yml
```

## Setup

`backend/.env` (never commit this — keep it in `.gitignore`):
```
GOOGLE_API_KEY=<your key>
MODEL_NAME=gemini-2.5-flash
GITHUB_PAT=<your token, repo scope>
GITHUB_MCP_URL=https://api.githubcopilot.com/mcp/
OWNER=your-github-username
REPO=your-repo-name
```

Run:
```bash
docker compose up --build
```

The poller starts automatically on app startup and checks the configured `OWNER`/`REPO` for open PRs every 30 seconds. Reviews are posted as a comment directly on the PR.

## Manual testing

`GET /github/get-tools` — lists all available GitHub MCP tools and their schemas, useful for confirming the MCP connection is alive.

## Status

- [x] MCP connection + tool discovery
- [x] Parallel PR data fetch
- [x] Intent understanding (LLM)
- [x] Per-file review fan-out
- [x] Post summary comment to PR
- [x] Dockerized

![PR Reviewer LangGraph Flow](images/pr_reviewer_langgraph_flow.png)
