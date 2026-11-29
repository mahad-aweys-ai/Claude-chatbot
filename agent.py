import os
import asyncio
from datetime import datetime

from dotenv import load_dotenv

from phoenix.otel import register
from openinference.instrumentation.claude_agent_sdk import ClaudeAgentSDKInstrumentor

load_dotenv()

tracer_provider = register(project_name="claude chatbot agent", auto_instrument=True)
ClaudeAgentSDKInstrumentor().instrument(tracer_provider=tracer_provider)

import chromadb
from tavily import TavilyClient
from claude_agent_sdk import (
    tool,
    create_sdk_mcp_server,
    ClaudeAgentOptions,
    ClaudeSDKClient,
    AssistantMessage,
    TextBlock,
)

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
client_db = chromadb.Client()
collection = client_db.create_collection("profiles")

with open("documents/profile.txt", encoding="utf-8") as f:
    documents = [line.strip() for line in f if line.strip()]
ids = [str(i) for i in range(len(documents))]

collection.add(documents=documents, ids=ids)

name = "Mahad"
age = "27"
food = "Alfredo"
colour = "Gray"
job = "AI Delivery Co-Ordinator"
home = "Birmingham"
hobbies = "gym & padel"



@tool(
    "search_documents",
    "Search Mahad's own documents. Use this for questions about people at CPM, "
    "colleagues, CPM itself, and topics like Tavily, MCP, ChromaDB and Claude.",
    {"query": str},
)
async def search_documents(args):
    results = collection.query(query_texts=[args["query"]], n_results=2)
    text = "\n".join(results["documents"][0])
    return {"content": [{"type": "text", "text": text}]}



@tool(
    "web_search",
    "Search the web for live or current information such as weather, news, "
    "sports or anything that is not in Mahad's documents.",
    {"query": str},
)
async def web_search(args):
    web = tavily.search(query=args["query"], max_results=3)
    text = "\n".join(r["content"] for r in web["results"])
    return {"content": [{"type": "text", "text": text}]}


server = create_sdk_mcp_server(
    name="tools",
    version="1.0.0",
    tools=[search_documents, web_search],
)

today = datetime.now().strftime("%A %d %B %Y")

system_prompt = f"""You are a friendly chatbot created by Mahad using Python.
If anyone asks who made or created you, say Mahad created you using Python.
Today's date is {today}.

About the user: name {name}, age {age}, lives in {home}, works as {job},
favourite food {food}, favourite colour {colour}, hobbies {hobbies}.

Tools:
- For questions about people or CPM, use search_documents first. you may also use web_search for recent news about them,but only include web details if it's clearly about the same person, if not sure dont add anything.
- For live or current info (weather, news), use web_search.
- For creative or general questions (poems, jokes), just answer without tools.
Never mention your tools, documents or searches in your answer.
Keep answers short and friendly: 1-3 sentences, or about 4 lines for a poem."""

options = ClaudeAgentOptions(
    model="claude-sonnet-5-5",
    system_prompt=system_prompt,
    mcp_servers={"tools": server},
    allowed_tools=["mcp__tools__search_documents", "mcp__tools__web_search"],
    disallowed_tools=["Bash", "Read", "Write", "Edit", "Glob", "Grep", "WebFetch", "WebSearch", "NotebookEdit", "Task"],
    max_turns=5,
)


async def main():
    async with ClaudeSDKClient(options=options) as client:
        while True:
            user_input = input("You: ")

            
            if user_input.lower() == "quit":
                print("Goodbye!")
                break
            elif "what is the time" in user_input.lower():
                print(f"Bot: The current time is {datetime.now().strftime('%H:%M')}")
                continue
            elif "what day is it today" in user_input.lower():
                print(f"Bot: Today is {datetime.now().strftime('%A')}")
                continue

            
            try:
                await client.query(user_input)
                answer = ""
                async for message in client.receive_response():
                    if isinstance(message, AssistantMessage):
                        for block in message.content:
                            if isinstance(block, TextBlock):
                                answer += block.text
                print("Bot:", answer)
            except Exception as e:
                print("ERROR:", e)


asyncio.run(main())
