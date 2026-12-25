from langchain_core.runnables import RunnableConfig
from .state import ReviewState
from .results import normalize, summarize_files
async def fetch_pr_meta(state: ReviewState, config: RunnableConfig):
    client = config["configurable"]["mcp_client"]
    meta = await client.call_tool(
        "pull_request_read",
        {
            "method": "get",
            "owner": state["owner"],
            "repo": state["repo"],
            "pullNumber": state["pr_number"],
        },
    )
    return {"pull_request": meta}


async def fetch_pr_files(state: ReviewState, config: RunnableConfig):
    client = config["configurable"]["mcp_client"]
    files = await client.call_tool(
        "pull_request_read",
        {
            "method": "get_files",
            "owner": state["owner"],
            "repo": state["repo"],
            "pullNumber": state["pr_number"],
            "perPage": 100,
        },
    )
    return {"changed_files": files}


async def fetch_pr_reviews(state: ReviewState, config: RunnableConfig):
    client = config["configurable"]["mcp_client"]
    reviews = await client.call_tool(
        "pull_request_read",
        {
            "method": "get_reviews",
            "owner": state["owner"],
            "repo": state["repo"],
            "pullNumber": state["pr_number"],
            "perPage": 100,
        },
    )
    return {"pr_context": {"reviews": reviews}}


async def fetch_pr_commits(state: ReviewState, config: RunnableConfig):
    client = config["configurable"]["mcp_client"]
    commits = await client.call_tool(
        "pull_request_read",
        {
            "method": "get_commits",
            "owner": state["owner"],
            "repo": state["repo"],
            "pullNumber": state["pr_number"],
            "perPage": 100,
        },
    )
    return {"pr_context": {"commits": commits}}


from langgraph.types import Send

from app.services.llm_service import llm


async def understand_pr(state: ReviewState, config: RunnableConfig):
    prompt = f"""Summarize what this PR does and why, in 2-3 sentences.

Title: {state['pull_request'].get('title')}
Description: {state['pull_request'].get('body', 'none')}
Commits: {[c.get('message') or (c.get('commit') or {}).get('message','') for c in state['pr_context'].get('commits', [])]}
Files changed: {[f['filename'] for f in state['changed_files']]}
"""
    response = await llm.ainvoke(prompt)
    return {"pr_context": {"intent_summary": response.content}}


async def create_plan(state: ReviewState, config: RunnableConfig):
    filenames = [f["filename"] for f in state["changed_files"]]
    return {"review_plan": filenames}


def dispatch_reviews(state: ReviewState):
    return [
        Send(
            "review_single_file",
            {"file": f, "intent": state["pr_context"].get("intent_summary", "")},
        )
        for f in state["changed_files"]
    ]


async def review_single_file(payload, config: RunnableConfig):
    file = payload["file"]
    if not file.get("patch"):
        return {"file_reviews":[{"filename":file["filename"],"issues":[],"skipped":"No patch available"}]}
    prompt = f"""Review this code diff for bugs, security issues, and quality problems.
PR intent: {payload['intent']}

File: {file['filename']}
Patch:
{file['patch']}

Respond as JSON: {{"filename": "...", "issues": [{{"severity": "low|medium|high", "comment": "..."}}]}}
If no issues, return empty issues list.
"""
    response = await llm.ainvoke(prompt)
    review = normalize(file["filename"], response.content)
    return {"file_reviews": [review]}


async def summarize(state: ReviewState, config: RunnableConfig):

    return {
        "summary": {
            "pr_number": state["pr_number"],
            "intent": state["pr_context"].get("intent_summary", ""),
            **summarize_files(state["file_reviews"]),
        }
    }


async def post_review(state: ReviewState, config: RunnableConfig):
    client = config["configurable"]["mcp_client"]
    summary = state["summary"]

    lines = [
        "## 🤖 AI Code Review",
        "",
        f"**Intent:** {summary['intent']}",
        "",
        f"**Files reviewed:** {summary['files_reviewed']} | **Skipped:** {summary['files_skipped']} | **Issues found:** {summary['total_issues']}",
        "",
    ]

    for review in summary["file_reviews"]:
        lines.append(f"### `{review['filename']}`")
        if review.get("skipped"):
            lines.append("Skipped — " + review["skipped"])
        elif not review.get("issues"):
            lines.append("No issues found.")
        for issue in review.get("issues", []):
            lines.append(f"- **[{issue['severity'].upper()}]** {issue['comment']}")
        lines.append("")

    body = "\n".join(lines)

    await client.call_tool(
        "add_issue_comment",
        {
            "owner": state["owner"],
            "repo": state["repo"],
            "issue_number": state["pr_number"],
            "body": body,
        },
    )
    return {}