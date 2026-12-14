from fastmcp import Client
from pathlib import Path
import asyncio

# server_path = "mcp_servers/weather_server.py"
server_path = "mcp_servers/KnowledgeBase/knowledgeBaseServer.py"

sample_inputs = {"search_knowledge_base":{"query" : "What is the company's leave policy?"}}
def result_to_text(res):
    parts = []

    for item in res.content:
        if item.type == "text":
            parts.append(item.text)

    return "".join(parts)

async def main():
    async with Client(Path(server_path)) as client:
        tools = await client.list_tools()
        print("Number of tools: " , len(tools))

        for tool in tools:
            print("Tool        :",tool.name)
            print("Description :",tool.description)
            print("Inputs      :",tool.input_schema)

            res = await client.call_tool(tool.name,sample_inputs.get(tool.name, {}))

            print("Result      :",result_to_text(res))

asyncio.run(main())