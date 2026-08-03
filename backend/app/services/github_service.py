from app.mcp.utils import execute_tool

class GitHubService:

    def __init__(self, client):
        self.client = client

    async def read_pr(self, owner, repo, pr_number, method="get"):
        return await execute_tool(
            self.client,
            "pull_request_read",
            {
                "method": method,
                "owner": owner,
                "repo": repo,
                "pullNumber": pr_number,
            },
        )