"""MCP server for the VR emulator. Start: python server.py (stdio). The tools are in vremu/tools."""
from vremu.tools import looking, moving, pointing, setting   # noqa: F401   each adds its tools to the server
from vremu.tools.app import mcp

if __name__ == "__main__":
    mcp.run()
