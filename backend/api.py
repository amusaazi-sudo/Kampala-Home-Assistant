import logging
import uuid
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langchain_core.messages import HumanMessage
from pydantic import BaseModel, Field

from agent import get_turn_tool_calls, graph
from database import init_db
from guards import check_user_message
from memory import init_memory, load_preferences
from tools import ALL_TOOLS

logger = logging.getLogger("api")

init_db()
init_memory()

app = FastAPI(title="Kampala Homes Assistant API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # the Next.js dev server
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str
    user_id: str = Field(default="guest", min_length=1, max_length=50, pattern=r"^[A-Za-z0-9_\- ]+$")
    thread_id: Optional[str] = None
    enabled_tools: Optional[list[str]] = None


class ChatResponse(BaseModel):
    reply: str
    thread_id: str
    tool_calls: list[dict] = []
    blocked: bool = False


@app.get("/health")
def health():
    """Quick check that the API is running."""
    return {"status": "ok"}


@app.get("/tools")
def list_tools():
    """List all tools so the UI can show an on/off switch for each one."""
    return [
        {"name": tool.name, "description": tool.description.strip().split("\n")[0]}
        for tool in ALL_TOOLS
    ]


@app.get("/preferences/{user_id}")
def get_preferences(user_id: str):
    """Show what the agent remembers about a user (long-term memory)."""
    return load_preferences(user_id.strip().lower())


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """Send one message to the agent and get its reply."""
    thread_id = request.thread_id or str(uuid.uuid4())

    check = check_user_message(request.message)
    if not check.allowed:
        return ChatResponse(reply=check.reason, thread_id=thread_id, blocked=True)

    config = {"configurable": {
        "thread_id": thread_id,
        "user_id": request.user_id.strip().lower(),
        "enabled_tools": request.enabled_tools,
    }}
    try:
        result = graph.invoke({"messages": [HumanMessage(content=request.message)]}, config)
    except Exception:
        logger.exception("Agent failed")
        raise HTTPException(status_code=502, detail="The AI service is unavailable right now. Please try again.")

    messages = result["messages"]
    return ChatResponse(
        reply=messages[-1].content,
        thread_id=thread_id,
        tool_calls=get_turn_tool_calls(messages),
    )
