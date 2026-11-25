from mcp.server.fastmcp import FastMCP

from rag import retrieve_knowledge


# Create an MCP server
mcp = FastMCP("Gmail-RAG-Server")


# Expose RAG retrieval as an MCP tool
@mcp.tool()
def search_knowledge_base(query: str, top_k: int = 3) -> list[str]:
    """
    Search the local knowledge base for information
    relevant to the given query.
    """

    results = retrieve_knowledge(query, top_k)

    return results


# Start the MCP server
if __name__ == "__main__":
    mcp.run(transport="stdio")
