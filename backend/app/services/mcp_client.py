from contextlib import AsyncExitStack
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

from app.core.env_config import settings
import json


class MCPClient:
    def __init__(self):
        self.session: ClientSession | None = None
        self._stack = AsyncExitStack()

    async def connect(self):
        read, write, _ = await self._stack.enter_async_context(
            streamablehttp_client(
                settings.GITHUB_MCP_URL,
                headers={"Authorization": f"Bearer {settings.GITHUB_PAT}"},
            )
        )

        self.session = await self._stack.enter_async_context(ClientSession(read, write))

        await self.session.initialize()

    async def disconnect(self):
        await self._stack.aclose()
        self.session = None

    async def list_tools(self):
        return (await self.session.list_tools()).tools

    async def call_tool(self, tool_name: str, arguments: dict):
        result = (await self.session.call_tool(tool_name, arguments)).content
        if not result:
            return None
        text = result[0].text
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return text
