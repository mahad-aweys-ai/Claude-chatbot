# Claude Chatbot Agent

An AI chatbot agent built with the **Claude Agent SDK** in Python. It answers questions using two tools that Claude chooses between: a **ChromaDB** knowledge base (RAG) and **Tavily** live web search. It runs with **Docker Compose**, and every request is traced in **Arize Phoenix**.

Built by Mahad Aweys.

---

## What it does

- Answers questions about people and topics in my own documents (`documents/profile.txt`) using semantic search in ChromaDB.
- Searches the web with Tavily for live information such as weather and news.
- Answers general and creative requests (poems, explanations) directly, without a tool.
- Remembers the conversation, so follow-up questions work.
- Records every request in Phoenix: the question, the tools used, the answer, and the token counts.

Claude decides which tool to use for each question. It isn't hardcoded.

---

## How it meets the assignment

| Step | Requirement | How it's met |
|---|---|---|
| 1 | Claude Agent SDK | `agent.py` uses `ClaudeSDKClient`, with tools registered through `create_sdk_mcp_server` |
| 2 | Docker Compose | `docker-compose.yml` runs two services, the chatbot and Phoenix, with one command |
| 3 | At least 2 tools | `search_documents` (ChromaDB) and `web_search` (Tavily) |
| 4 | Tracing | Arize Phoenix with OpenInference instrumentation records agent runs, tool calls and token usage |

---

## Architecture

```
User question
     │
     ▼
Claude Agent (agent.py)
     │  decides which tool to use
     ├──► search_documents ──► ChromaDB (documents/profile.txt)
     ├──► web_search ────────► Tavily web search
     └──► no tool (answers directly)
     │
     ▼
Answer printed to the user
     │
     └── every step traced ──► Arize Phoenix (localhost:6006)
```

---

## Project structure

```
Claude-chatbot/
├── agent.py              # The agent: tools, system prompt, chat loop, tracing
├── documents/
│   └── profile.txt       # Knowledge base, one fact per line
├── Dockerfile            # Builds the chatbot image
├── docker-compose.yml    # Runs the chatbot and Phoenix together
├── requirements.txt      # Python packages
├── .env.example          # Template for API keys (real .env is not committed)
├── .gitignore            # Keeps .env out of GitHub
├── .dockerignore         # Keeps .env out of the Docker image
├── screenshots/          # Phoenix tracing evidence
└── archive/              # Earlier versions of the chatbot, kept for reference
```

---

## How to run it

### 1. Add your API keys

Copy `.env.example`, rename the copy to `.env`, and fill in your own keys:

```
ANTHROPIC_API_KEY=your-key-here
TAVILY_API_KEY=your-key-here
```

### 2. Start everything with Docker

Make sure Docker Desktop is running, then:

```bash
docker compose run --build --rm chatbot
```

This builds the chatbot, starts Phoenix, and opens the chat. The first run takes a few minutes while packages and the ChromaDB search model download.

### 3. Chat

Type questions at the `You:` prompt. Type `quit` to exit.

Example questions:

- `tell me about jenny woodliffe` uses the documents (and the web for recent news)
- `what's the weather in London tomorrow` uses web search
- `write me a short poem about padel` uses no tool
- `what is the time` is answered instantly from the system clock

### 4. View the traces

Open **http://localhost:6006** and select the **claude chatbot agent** project.

### 5. Stop everything

```bash
docker compose down
```

### Adding new knowledge

Add a line to `documents/profile.txt` and restart the bot. Each line is loaded into ChromaDB as one fact, so there's no code to change.

---

## Tracing results (Phoenix)

### Agent trace

Claude received the question, used `ToolSearch` to see its available tools, then called `search_documents` and `web_search` before combining both into one answer.

![Agent trace](screenshots/agent-trace.png)

### Spans overview

Every step of a single request, including the agent run and each tool call.

![Spans overview](screenshots/spans-overview.png)

### Token usage

Phoenix records the model and token counts for each run. For the question *"tell me about jenny woodliffe"*:

| Metric | Value |
|---|---|
| Model | claude-sonnet-5-5 |
| Prompt tokens | 31,453 |
| Completion tokens | 157 |
| Total tokens | 31,610 |

![Token counts](screenshots/token-count.png)

**What the tracing showed:** the question itself is only a few words, but the prompt was over 31,000 tokens. Most of that is hidden context the Agent SDK sends on every call: its built-in instructions, the tool definitions, my system prompt, and the results from ChromaDB and Tavily. Phoenix also showed that most of these prompt tokens were served from **prompt caching**, which makes repeated calls cheaper. The cost column shows $0 because Phoenix doesn't have a price for this model, not because the call was free.

---

## Design decisions

- **Claude chooses the tools.** An earlier version (in `archive/`) ran both searches on every question. Letting the agent choose saves Tavily searches and tokens.
- **Documents first for people.** The system prompt tells Claude to check the documents before the web for people, and to only use web details that are clearly about the same person. This avoids mixing up people who share a name.
- **Built-in tools disabled.** The Agent SDK includes tools for running commands and editing files. These are blocked with `disallowed_tools`, so the bot can only use my two tools and can't touch the computer.
- **Time and date are hardcoded.** Claude can't know the current time, so these come straight from the system clock: free and instant.
- **Facts in a text file.** Knowledge lives in `profile.txt` rather than in the code, so it's easy to update.
- **Secrets stay private.** `.env` is excluded by `.gitignore` and `.dockerignore`. Keys are passed into the container at runtime with `env_file`.

---

## Tech stack

- Python 3.12
- Claude Agent SDK (Anthropic)
- ChromaDB (vector database for semantic search)
- Tavily (web search API)
- Docker and Docker Compose
- Arize Phoenix with OpenInference (tracing)
