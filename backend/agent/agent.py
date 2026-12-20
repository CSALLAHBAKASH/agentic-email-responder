import asyncio
import json
from typing import Annotated, TypedDict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

from .tools import TOOLS, llm

llm_with_tools = llm.bind_tools(TOOLS)


class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


SYSTEM_PROMPT = (
    "You triage a single email using the tools available to you.\n"
    "1. Always call `categorize_email` first — every later decision depends on the category.\n"
    "2. After getting the category:\n"
    "   - If the category is `newsletter` or `spam_or_promo`, skip `draft_reply` entirely; "
    "call `flag_urgent` once, then stop.\n"
    "   - For every other category, call BOTH `flag_urgent` and `draft_reply` together in the same turn.\n"
    "3. Once you've called every tool this email needs, reply with one plain-text sentence "
    "summarizing what you did, and do not call any more tools."
)


async def agent_node(state: AgentState) -> dict:
    response = await llm_with_tools.ainvoke([SystemMessage(SYSTEM_PROMPT), *state["messages"]])
    return {"messages": [response]}


def should_continue(state: AgentState) -> str:
    last_message = state["messages"][-1]
    return "tools" if getattr(last_message, "tool_calls", None) else END


graph = StateGraph(AgentState)
graph.add_node("agent", agent_node)
graph.add_node("tools", ToolNode(TOOLS))
graph.add_edge(START, "agent")
graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
graph.add_edge("tools", "agent")

email_agent = graph.compile()


def extract_trace(messages: list[BaseMessage]) -> list[dict]:
    """Turn the raw message history into an ordered list of {tool, input, output} steps."""
    trace = []
    for i, msg in enumerate(messages):
        if isinstance(msg, AIMessage) and msg.tool_calls:
            for call in msg.tool_calls:
                result_msg = next(
                    (m for m in messages[i + 1:] if getattr(m, "tool_call_id", None) == call["id"]),
                    None,
                )
                output = None
                if result_msg:
                    try:
                        output = json.loads(result_msg.content)
                    except (TypeError, json.JSONDecodeError):
                        output = result_msg.content

                trace.append({
                    "step": len(trace) + 1,
                    "tool": call["name"],
                    "input": call["args"],
                    "output": output,
                })
    return trace


def extract_results(trace: list[dict]) -> dict:
    """Pull the latest category/draft/urgency reading out of a trace."""
    results = {"category": None, "draft": None, "urgent": None}
    for step in trace:
        if step["tool"] == "categorize_email":
            results["category"] = step["output"]
        elif step["tool"] == "draft_reply":
            results["draft"] = step["output"]
        elif step["tool"] == "flag_urgent":
            results["urgent"] = step["output"]
    return results


async def run_agent_on_email(subject: str, body: str, voice_sample: str) -> dict:
    initial_message = HumanMessage(
        f"New email.\n\nSubject: {subject}\n\nBody:\n{body}\n\n"
        f"Voice sample (how the account owner writes):\n{voice_sample}"
    )
    final_state = await email_agent.ainvoke({"messages": [initial_message]})
    trace = extract_trace(final_state["messages"])
    return {"trace": trace, **extract_results(trace)}


def run_agent_on_email_sync(subject: str, body: str, voice_sample: str) -> dict:
    """Synchronous helper for standalone CLI/test scripts."""
    return asyncio.run(run_agent_on_email(subject, body, voice_sample))
