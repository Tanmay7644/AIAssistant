from fastmcp import FastMCP
import logging
mcp = FastMCP("Knowledge Base Server")
from rag import search

logger = logging.getLogger(__name__)

@mcp.tool()
def search_knowledge_base(query):
    """Searches the Zorvex Technologies company knowledge base: leave, medical, HR, hiring, tech, incident reports and travel expense policies. Use it for any question about company policies or documents. Returns the most relevant passages with their source."""

    results = search(query,2)
    logger.info(f"Knowledge Base Search: {query}")
    for r in results:
        logger.info(f"{r['score']:.2f} - {r['source']} - #{r['chunk_id']}")


    blocks = []

    for r in results:
        score = r["score"]
        source = r["source"]
        chunk_id = r["chunk_id"]
        text = r["text"]

        header = f"[{source} #{chunk_id}]"
        block = f"{header}\n{text}"

        blocks.append(block)

    return "\n\n".join(blocks)


mcp.run(show_banner=False)