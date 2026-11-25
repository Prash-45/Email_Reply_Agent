import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def search_knowledge_base(query: str, top_k: int = 3):

    server_path = Path(__file__).with_name("rag_mcp_server.py")

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(server_path)]
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            result = await session.call_tool(
                "search_knowledge_base",
                {
                    "query": query,
                    "top_k": top_k
                }
            )

            if result.isError:
                raise RuntimeError("MCP RAG tool failed")

            retrieved_text = [
                item.text
                for item in result.content
                if item.type == "text"
            ]

            return retrieved_text


def search_knowledge_base_sync(query: str, top_k: int = 3):

    return asyncio.run(
        search_knowledge_base(query, top_k)
    )