from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel
from app.graph.state import ReviewState
from app.graph.graph import graph
from app.mcp.utils import execute_tool
import json
from typing import Literal

router = APIRouter(prefix="/github", tags=["GitHub"])


@router.get("/get-tools")
async def get_tools(request: Request):
    client = request.app.state.mcp_client
    tools = await client.list_tools()

    tool_list = [
        {
            "tool_name": t.name,
            "tool_description": t.description,
            "input_schema": t.inputSchema,
        }
        for t in tools
    ]

    return {"tools": tool_list}
