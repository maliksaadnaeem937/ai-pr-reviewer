import asyncio
from app.services.mcp_client import MCPClient
from app.graph.graph import graph
from app.graph.state import ReviewState
import json
from app.core.env_config import settings

class PRPoller:
    def __init__(self, client: MCPClient):
        self.client = client
        self.reviewed_prs = {}

    async def start(self):
        print("POLLER STARTED", flush=True)
        while True:
            try:
                await self.check_pull_requests()
                print("poll cycle done", flush=True)
            except Exception as e:
                print("PR Poller Error:", e, flush=True)
            await asyncio.sleep(30)

    async def check_pull_requests(self):
        prs = await self.client.call_tool(
            "list_pull_requests",
            {"owner": settings.OWNER, "repo": settings.REPO, "state": "open"},
        )

        for pr in prs:
            pr_number = pr["number"]
            sha = pr["head"]["sha"]

            if self.reviewed_prs.get(pr_number) == sha:
                continue

            await self.review_pr(pr)
            self.reviewed_prs[pr_number] = sha

    async def review_pr(self, pr):
        print("pr review called")
        owner, repo = pr["head"]["repo"]["full_name"].split("/")
        pr_number = pr["number"]

        initial_state: ReviewState = {
            "owner": owner,
            "repo": repo,
            "pr_number": pr_number,
            "pull_request": {},
            "changed_files": [],
            "pr_context": {},
            "review_plan": [],
            "file_reviews": [],
            "summary": {},
        }
        result = await graph.ainvoke(
            initial_state,
            config={"configurable": {"mcp_client": self.client}},
        )
        print(result)
