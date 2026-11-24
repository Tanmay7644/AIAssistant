from openai import OpenAI
from ddgs import DDGS
import json
from dotenv import load_dotenv;
import os
load_dotenv()

# Connect to local Ollama
client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

# Actual search function
def web_search(query):
    results = DDGS().text(query, max_results=5)

    formatted_results = []

    for item in results:
        data = {
            "title": item["title"],
            "url": item["href"],
            "description": item["body"]
        }

        formatted_results.append(data)

    return json.dumps(formatted_results)

# Give Qwen a tool definition
tools = [
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "Search the web for current information",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query"
                    }
                },
                "required": ["query"]
            }
        }
    }
]

messages = [
    {
        "role": "user",
        "content": "Find the latest AI developments"
    }
]

# Agent loop
while True:

    response = client.chat.completions.create(
        model="qwen3:4b",
        messages=messages,
        tools=tools
    )

    assistant_message = response.choices[0].message

    messages.append(
        assistant_message.model_dump(exclude_none=True)
    )

    # If there are no tool calls, we have the final answer
    if not assistant_message.tool_calls:
        print(assistant_message.content)
        break

    # Execute requested tools
    for tool_call in assistant_message.tool_calls:

        function_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)

        if function_name == "web_search":
            result = web_search(arguments["query"])
        else:
            result = "Unknown tool"

        # Send search result back to Qwen
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": result
        })
