import uuid

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.runnables import RunnableConfig
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

import config as settings
from guards import check_user_message
from database import init_db
from memory import format_preferences, init_memory, load_preferences
from prompts import SYSTEM_PROMPT
from tools import ALL_TOOLS

base_llm = ChatOpenAI(
    model=settings.MODEL_NAME,
    api_key=settings.OPENROUTER_API_KEY,
    base_url=settings.OPENROUTER_BASE_URL,
    max_tokens=settings.MAX_TOKENS,
    temperature=settings.TEMPERATURE,
)
TOOLS_BY_NAME = {t.name: t for t in ALL_TOOLS}


def get_enabled_tools(config: RunnableConfig) -> list:
    """Return the tools the user switched on (all tools if not specified)."""
    names = config["configurable"].get("enabled_tools")
    if names is None:
        return ALL_TOOLS
    return [TOOLS_BY_NAME[name] for name in names if name in TOOLS_BY_NAME]


def agent_node(state: MessagesState, config: RunnableConfig):
    """Ask the LLM what to do next, reminding it of this user's saved preferences."""
    user_id = config["configurable"].get("user_id", "guest")
    prefs = format_preferences(load_preferences(user_id))
    system = SystemMessage(content=f"{SYSTEM_PROMPT}\n\nSaved preferences for this user:\n{prefs}")

    tools = get_enabled_tools(config)
    llm = base_llm.bind_tools(tools) if tools else base_llm
    return {"messages": [llm.invoke([system] + state["messages"])]}


def build_graph():
    """agent -> (tools -> agent)* -> END, with short-term memory per thread."""
    builder = StateGraph(MessagesState)
    builder.add_node("agent", agent_node)
    builder.add_node("tools", ToolNode(ALL_TOOLS))
    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", tools_condition)
    builder.add_edge("tools", "agent")
    return builder.compile(checkpointer=InMemorySaver())


graph = build_graph()


def get_turn_tool_calls(messages) -> list[dict]:
    """Return the tool calls made since the user's latest message."""
    last_human = max(i for i, m in enumerate(messages) if m.type == "human")
    return [
        {"name": call["name"], "args": call["args"]}
        for msg in messages[last_human:]
        for call in (getattr(msg, "tool_calls", None) or [])
    ]


if __name__ == "__main__":
    init_db()
    init_memory()
    user_id = input("Your name: ").strip().lower() or "guest"
    run_config = {"configurable": {"thread_id": str(uuid.uuid4()), "user_id": user_id}}
    print("Kampala Homes Assistant (type 'quit' to exit)")

    while (question := input("\nYou: ").strip()).lower() not in {"quit", "exit"}:
        check = check_user_message(question)
        if not check.allowed:
            print("  [guard] blocked")
            print("Agent:", check.reason)
            continue
        result = graph.invoke({"messages": [HumanMessage(content=question)]}, run_config)
        for call in get_turn_tool_calls(result["messages"]):
            print(f"  [tool] {call['name']}({call['args']})")
        print("Agent:", result["messages"][-1].content)