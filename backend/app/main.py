import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.services.mcp_client import MCPClient
from app.routers.github import router as github_router
from app.services.pr_pooler import PRPoller


@asynccontextmanager
async def lifespan(app: FastAPI):
    client = MCPClient()
    await client.connect()
    app.state.mcp_client = client

    poller = PRPoller(client)
    poller_task = asyncio.create_task(poller.start())
    app.state.poller_task = poller_task  # keep a strong reference

    yield

    poller_task.cancel()
    await client.disconnect()


app = FastAPI(lifespan=lifespan, title="AI Code Reviewer", version="1.0.0")


@app.get("/")
async def root():
    return {"status": "running"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


app.include_router(github_router)
