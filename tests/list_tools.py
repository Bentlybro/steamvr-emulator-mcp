"""Starts server.py as an MCP client does, and asks for its tools and for vr_check."""
import asyncio
import os
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "server.py")


async def main():
    async with stdio_client(StdioServerParameters(command=sys.executable, args=[SERVER])) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            names = sorted(t.name for t in (await session.list_tools()).tools)
            print(len(names), "tools:", ", ".join(names))
            assert {"vr_see", "vr_aim", "vr_click", "vr_do", "vr_switch", "vr_check"} <= set(names)
            print((await session.call_tool("vr_check", {})).content[0].text)


asyncio.run(main())
