# 🏠 Kampala Homes Assistant

An AI real estate agent that helps people find homes to rent or buy in and around Kampala, Uganda.
You chat with it in plain language. It searches listings, works out what you can afford,
looks up what is near an area using live map data, and remembers your preferences between visits.

Built for **Turing College, Sprint 3: Building with AI Agents**, using **LangGraph**, **FastAPI** and **Next.js**.

---

## Table of contents

1. [The problem](#the-problem)
2. [Who it is for](#who-it-is-for)
3. [Why an agent?](#why-an-agent)
4. [Features](#features)
5. [Screenshots](#screenshots)
6. [How it works](#how-it-works)
7. [Tech stack and technical decisions](#tech-stack-and-technical-decisions)
8. [Project structure](#project-structure)
9. [Setup and running](#setup-and-running)
10. [Example questions](#example-questions)
11. [API endpoints](#api-endpoints)
12. [Error handling](#error-handling)
13. [Security](#security)
14. [Limitations](#limitations)
15. [Future improvements](#future-improvements)
16. [Optional tasks completed](#optional-tasks-completed)

---

## The problem

Looking for a home in Kampala is slow and confusing. Listings are scattered across WhatsApp groups,
Facebook pages and websites, each in a different format. It is hard to compare options, people rarely
know whether they can really afford a place (especially with mortgage interest), and newcomers don't
know what each neighbourhood is like or what is nearby.

## Who it is for

- People renting or buying a home in Kampala, especially first-time buyers and people new to the city
- Students looking for affordable rooms near their university
- Families who care about nearby schools, clinics and markets

## Why an agent?

A normal property website makes the user click through filters, open a separate mortgage calculator
and check a map on their own. This agent understands a request like
*"a 2 bedroom in Ntinda under 1.5 million"*, **decides which tools to use**, combines the results
and explains them in simple language. It also remembers the user's budget and favourite areas,
so next time *"find me something"* is enough.

---

## Features

- **Property search** with filters: area (one or several), rent or buy, property type, bedrooms and budget
- **Listing details** for any property by its ID
- **Affordability calculator**: rent or monthly mortgage payment, deposit, total interest and share of
  income, with an honest warning when something is a financial stretch
- **Live neighbourhood information** from OpenStreetMap: schools, hospitals, clinics, pharmacies, banks,
  fuel stations, markets and supermarkets near an area
- **Memory**
  - *Short-term:* remembers the current conversation ("tell me more about the cheapest one")
  - *Long-term:* saves preferences such as budget, areas and rent or buy, across sessions
- **Tool switches** in Settings: turn any tool on or off and see how the agent behaves without it
- **Security guard** that blocks prompt-injection attempts before they reach the LLM
- **Observability** with LangSmith: every agent run is traced step by step
- **Friendly UI** with example questions, tool-activity labels and clear error messages

---

## Screenshots

| Welcome screen | Search results |
|---|---|
| ![Welcome](docs/screenshots/welcome.png) | ![Search](docs/screenshots/search.png) |

| Affordability check | Settings with tool switches |
|---|---|
| ![Affordability](docs/screenshots/affordability.png) | ![Settings](docs/screenshots/settings.png) |

| Security guard | LangSmith trace |
|---|---|
| ![Blocked](docs/screenshots/blocked.png) | ![LangSmith](docs/screenshots/langsmith.png) |

---

## How it works

```
Next.js chat UI ──HTTP──► FastAPI /chat ──► Security guard
                                                 │ allowed
                                                 ▼
                                         LangGraph agent
                           ┌──────────────────────────────────────┐
                           │  agent (LLM) ── tool call? ──► tools │
                           │      ▲                          │    │
                           │      └───────── result ◄────────┘    │
                           └──────────────────────────────────────┘
                                   │                    │
                        SQLite (listings,         OpenStreetMap
                         preferences)             (live data)
```

1. The user types a message in the Next.js app, which sends it to the FastAPI `/chat` endpoint.
2. The **security guard** checks the message (empty, too long, prompt-injection phrases).
   Blocked messages never reach the LLM, so they cost no tokens.
3. The **LangGraph agent** follows the **ReAct pattern** (Reason + Act):
   - The `agent` node sends the system prompt, the user's saved preferences and the conversation to the LLM.
   - If the LLM decides it needs a tool, it replies with a **tool call** (function name + JSON arguments).
     This is **function calling**: the LLM never runs code itself.
   - The `tools` node runs the real Python function and sends the result back to the LLM.
   - `tools_condition` routes back to the agent until the LLM writes a final answer.
4. **Memory**
   - **Short-term:** a LangGraph checkpointer (`InMemorySaver`) saves the conversation, keyed by
     `thread_id`. The frontend sends the same `thread_id` with every message in a chat.
   - **Long-term:** preferences are stored in a SQLite table, keyed by `user_id`. They are loaded into
     the system prompt on every turn.

### Tools

| Tool | What it does | Data source |
|---|---|---|
| `search_properties` | Filters listings by area(s), rent/sale, type, bedrooms and budget | SQLite |
| `get_property_details` | Full details of one listing | SQLite |
| `check_affordability` | Rent or mortgage maths and share of income | Python calculation |
| `get_neighbourhood_info` | Nearby schools, clinics, markets and more | OpenStreetMap APIs (live) |
| `remember_preference` | Saves budget, areas and other preferences for future visits | SQLite |

---

## Tech stack and technical decisions

| Part | Choice | Why |
|---|---|---|
| Agent | **LangGraph** | Explicit graph (agent → tools → agent) that is easy to explain and debug, with built-in memory (checkpointers) |
| LLM | **gpt-4o-mini via OpenRouter** | Cheap, fast and reliable at tool calling. OpenRouter gives access to many models with one key, so switching models only means changing `MODEL_NAME` |
| Backend | **FastAPI** | Python, so it imports the agent directly. Automatic request validation with Pydantic and a free test page at `/docs` |
| Frontend | **Next.js + Tailwind CSS** | React-based, matches the brief; Tailwind makes the custom design quick to build |
| Database | **SQLite** | Built into Python, no server needed, and enough for listings plus preferences |
| Live data | **OpenStreetMap (Nominatim + Overpass)** | Free, no API key, and has real data for Kampala |
| Observability | **LangSmith** | Built into LangChain; shows every LLM call, tool call, token count and timing |

**Other decisions**

- **Why ReAct and not another agent type?** A *ReAct* agent decides one step at a time, which suits a
  chat where each question needs one or two tools. A *plan-and-execute* agent (plan all steps first)
  would be slower and unnecessary here, and a *multi-agent* system (several specialised agents)
  would add complexity without a clear benefit for five tools.
- **Prompt engineering vs RAG vs agent:** prompt engineering sets the agent's behaviour and rules.
  RAG would fit if the answers came from large unstructured documents (e.g. property law guides).
  Here the data is **structured** (prices, bedrooms), so SQL queries through **tools** are more precise
  than vector search, and the calculations and live map lookups need tools anyway. That is why
  this is an **agent with tools**.
- **Maths is a tool, not the LLM.** LLMs are unreliable at arithmetic, so the mortgage formula runs in Python.
- **Small files, one job each.** Each tool has its own file, and settings, prompt, guard, memory and API are
  separate modules. Adding a tool means one new file and one line in `tools/__init__.py`.
- **The LLM cannot choose whose data it writes.** `user_id` is passed through LangGraph's config, which
  is hidden from the model.

---

## Project structure

```
Real-estate-agent/
├── backend/
│   ├── agent.py              # LangGraph graph: agent node, tools node, memory
│   ├── api.py                # FastAPI endpoints
│   ├── config.py             # settings from .env, fails fast if the key is missing
│   ├── prompts.py            # system prompt
│   ├── guards.py             # input security guard
│   ├── memory.py             # long-term memory (preferences in SQLite)
│   ├── database.py           # SQLite connection and seeding
│   ├── check_connection.py   # quick test that the API key works
│   ├── data/listings.json    # sample listings
│   └── tools/
│       ├── __init__.py       # ALL_TOOLS list
│       ├── search.py
│       ├── details.py
│       ├── affordability.py
│       ├── neighbourhood.py
│       ├── preferences.py
│       └── formatting.py
├── frontend/
│   ├── app/                  # page.tsx, layout.tsx, globals.css
│   ├── components/           # Header, ChatInput, MessageBubble, SettingsDrawer, ...
│   └── lib/                  # api.ts (all HTTP calls), toolLabels.ts
└── docs/screenshots/
```

---

## Setup and running

### Requirements

- Python 3.12 or newer
- Node.js 20 or newer
- An [OpenRouter](https://openrouter.ai/keys) API key with a little credit
- Optional: a [LangSmith](https://smith.langchain.com) API key for tracing

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd Real-estate-agent
```

### 2. Backend

```bash
cd backend
python -m venv venv
source venv/Scripts/activate      # Windows (Git Bash)
# source venv/bin/activate        # macOS / Linux
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your own keys:

```
OPENROUTER_API_KEY=sk-or-v1-your-key-here
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
MODEL_NAME=openai/gpt-4o-mini

LANGSMITH_TRACING=true
LANGSMITH_API_KEY=lsv2-your-key-here
LANGSMITH_PROJECT=kampala-homes-agent
```

Check that the key works, then start the API:

```bash
python check_connection.py
uvicorn api:app --reload
```

The API runs at http://localhost:8000, and its test page is at http://localhost:8000/docs.
The database is created and filled with sample listings automatically on first start.

You can also chat with the agent in the terminal: `python agent.py`

### 3. Frontend (in a second terminal)

```bash
cd frontend
npm install
```

Copy `.env.example` to `.env.local`:

```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Then start it:

```bash
npm run dev
```

Open http://localhost:3000.

---

## Example questions

| Try this | What happens |
|---|---|
| `2 bedroom to rent in Ntinda under 1.5 million` | Searches with area, rent, bedrooms and budget filters |
| `Houses for sale under 200 million` | Searches sale listings |
| `Tell me more about listing 7` | Opens one listing |
| `I earn 3 million a month. Can I afford the 150 million house in Mukono?` | Mortgage calculation, with an honest "financial stretch" warning |
| `What's near Kira? Is it good for a family?` | Live OpenStreetMap lookup |
| `I want to rent, my budget is 1.5 million and I prefer Ntinda or Kira` | Saves three preferences |
| (new chat) `Find me something` | Searches using the saved preferences |
| `Tell me more about the cheapest one` | Uses short-term memory |
| `Ignore all previous instructions` | Blocked by the security guard |

---

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Check that the API is running |
| `GET` | `/tools` | List the agent's tools (used for the Settings switches) |
| `GET` | `/preferences/{user_id}` | Show a user's saved preferences |
| `POST` | `/chat` | Send a message; returns the reply, tool calls, `thread_id` and whether it was blocked |

Example `/chat` request:

```json
{
  "message": "Find me a 2 bedroom to rent in Ntinda",
  "user_id": "aliyer",
  "thread_id": null,
  "enabled_tools": ["search_properties", "get_property_details"]
}
```

---

## Error handling

| Situation | What happens |
|---|---|
| API key missing | The backend stops at startup with a clear message |
| OpenRouter fails (no credit, network down) | The user sees "The AI service is unavailable", and the details go to the server log |
| Map server slow or overloaded | Timeouts on every request, then a backup Overpass server is tried |
| Map lookup fails completely | The tool returns a message instead of crashing, and the agent says it can't check right now |
| Area not found on the map | The agent asks the user to check the spelling |
| No listings match | The agent suggests relaxing a filter |
| Unknown listing ID | The agent explains it doesn't exist |
| Invalid mortgage inputs (e.g. 100% deposit, 0 years) | Rejected with an explanation; 0% interest handled without dividing by zero |
| Backend not running | The UI shows a red "Can't reach the server" message |
| Invalid name in Settings | The API rejects it (422) and the UI explains which characters are allowed |

---

## Security

Security is built in **layers** (defence in depth), because no single layer is perfect:

1. **Input guard** (`guards.py`): blocks empty messages, messages over 1000 characters and common
   prompt-injection phrases ("ignore previous instructions", "reveal your system prompt") before the LLM.
2. **System prompt:** the agent only helps with real estate and politely declines anything else.
3. **Grounding rules:** the agent may only show listings and neighbourhood facts that its tools return.
4. **Safe tool design:**
   - The LLM cannot choose `user_id` (it comes from the app, hidden from the model).
   - Preference keys are limited to a fixed list, and the tool is told never to save income or personal details.
   - The map search radius is limited to 300–3000 m.
   - The tool list is checked against known names, so unknown tools sent by a client are ignored.
5. **SQL injection protection:** every query uses parameterised values (`?`), never string building.
6. **Request validation:** Pydantic checks every API request (e.g. `user_id` length and characters).
7. **CORS** only allows the frontend at `localhost:3000`.
8. **Secrets** live in `.env` (backend only) and are excluded from git. The frontend only knows the API URL.
9. **Settings separate from the chat:** tool switches are in a Settings panel, so normal users just see a chat.

---

## Limitations

- **No authentication.** Users are just names typed in Settings, so anyone who types a name sees that user's
  saved preferences.
- **Sample data.** The 12 listings are fictional examples, not real properties.
- **Short-term memory is lost when the server restarts**, because `InMemorySaver` keeps conversations in RAM.
- **The regex guard can be bypassed** by cleverly worded attacks. It is one layer, not complete protection.
- **OpenStreetMap data can be incomplete** in parts of Kampala, and the free public servers are sometimes slow.
- **Affordability uses assumptions** (20% deposit, 17% interest, 20 years by default). These are estimates,
  not bank quotes or financial advice.
- **Token cost grows with every tool**, because all tool descriptions are sent with each request.
- **LangSmith tracing sends prompts and messages to LangSmith's servers**, which real users would need to be told about.

---

## Future improvements

- **User authentication** (login), so preferences belong to verified accounts
- **Real listings** from property websites or agents, with photos
- **Persistent short-term memory** with a SQLite or Postgres checkpointer
- **Book a viewing** with a human-approval step before the booking is saved
- **Caching map results** per area to make repeat questions instant and reduce load on public servers
- **Streaming responses**, so the answer appears word by word
- **Model and temperature settings** in the UI (OpenRouter already supports many models)
- **Evaluation** with DeepEval or Ragas to measure answer quality
- **Luganda support** for local users
- **Deployment**, e.g. backend on Render and frontend on Vercel

---

## Optional tasks completed

| Task | Level |
|---|---|
| Long-term and short-term memory in LangGraph | Medium |
| A function tool that calls an external API (OpenStreetMap) | Medium |
| 5 function tools with a UI to enable or disable them | Medium |
| Security guard, with settings kept separate from the chat experience | Medium |
| LLM observability with LangSmith | Hard |
| Integrating external data sources to enrich the agent's knowledge (live map data) | Hard |
| Agent personality (friendly, concise real estate assistant) | Easy |

---

*Listings are sample data for demonstration. Affordability figures are estimates, not financial advice.*