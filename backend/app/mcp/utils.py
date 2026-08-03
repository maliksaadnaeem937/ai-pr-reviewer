# app/utils/mcp.py

import json
from fastapi import HTTPException

async def execute_tool(client, tool_name: str, arguments: dict):
    try:
        result = await client.call_tool(tool_name, arguments)

        if not result:
            raise HTTPException(500, "Empty response from MCP server.")

        response = result[0]

        if getattr(response, "isError", False):
            raise HTTPException(400, response.text)

        return json.loads(response.text)

    except HTTPException:
        raise

    except json.JSONDecodeError:
        raise HTTPException(500, "Invalid JSON returned by MCP server.")

    except Exception as e:
        raise HTTPException(500, str(e))