"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State passed through the LangGraph nodes."""
    conversation: list[types.Content]
    tools: list[dict]
    session: ClientSession
    asker_id: str
    ai_calls: int
    steps: list[dict]
    tool_results: list[dict]
    reply: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    pending_tool_calls: list


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model and update state with the result."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Append the model's reply to conversation
    state["conversation"].append(result["content"])
    
    # Update counters
    state["ai_calls"] += 1
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    # Record this AI step
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Save the reply text if present
    if result["text"]:
        state["reply"] = result["text"]
    
    # Save any tool calls for the next step
    state["pending_tool_calls"] = result["tool_calls"]
    
    return state


async def tool_step(state: AgentState) -> AgentState:
    """Call the requested tools and update state with results."""
    calls_and_results = []
    
    for call in state["pending_tool_calls"]:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
        except Exception as e:
            result = e
        elapsed = time.time() - start
        
        # Record this tool step
        state["steps"].append(make_tool_step(call.name, result, elapsed))
        
        # Save the tool result data
        state["tool_results"].append({"name": call.name, "data": result})
        
        # Collect for the tool reply message
        calls_and_results.append((call, result))
    
    # Create the tool reply message for the model
    reply_content = tool_reply(calls_and_results)
    state["conversation"].append(reply_content)
    
    # Clear pending tool calls
    state["pending_tool_calls"] = []
    
    return state


def should_continue(state: AgentState) -> str:
    """Decide whether to call tools, or end."""
    # Stop if we've hit the AI call limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return "end"
    
    # Continue to tools if the model requested any
    if len(state["pending_tool_calls"]) > 0:
        return "tools"
    
    # Otherwise we're done
    return "end"


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get the available tools
    tools = await list_tools(session)
    
    # Initialize state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "session": session,
        "asker_id": asker_id,
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "reply": "",
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "pending_tool_calls": [],
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", "end": END})
    graph.add_edge("tools", "model")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
