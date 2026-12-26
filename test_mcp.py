import asyncio
import sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    params = StdioServerParameters(
        command=sys.executable,
        args=[str(Path("private_server.py").resolve())]
    )

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            print("\nMCP connection successful.")

            tools = await session.list_tools()

            print(f"\nDiscovered {len(tools.tools)} tools:")

            for tool in tools.tools:
                print("-", tool.name)

            result = await session.call_tool(
                "list_caselists", {}
            )

            if result.isError:
                raise RuntimeError(str(result.content))

            print("\nLive MCP tool call successful.")


asyncio.run(main())
