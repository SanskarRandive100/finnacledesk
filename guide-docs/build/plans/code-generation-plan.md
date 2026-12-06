# Module 3b: Code Generation Plan

## Step 1: Implement guard.refusal_for()
- [x] Import `re` module at the top of guard.py
- [x] Define regex pattern: `STAFF_ID_PATTERN = re.compile(r'\b[Ee]\d{3}\b')`
  - `\b` ensures word boundaries (won't match inside "E0123" or "XE012")
  - `[Ee]` matches both upper and lower case
  - `\d{3}` matches exactly 3 digits
- [x] In `refusal_for()`: find all staff IDs in text using `pattern.findall(text)`
- [x] Normalize IDs to uppercase for comparison: `[id.upper() for id in found_ids]`
- [x] Check if any normalized ID doesn't match the asker_id
- [x] If mismatch found, return `{"title": "Access denied", "reason": "You can only view your own expense claims and information."}`
- [x] If no mismatch (no IDs or all match), return `None`

## Step 2: Set up agent.py imports and constants
- [x] Import `time` for timing tool calls
- [x] Import `TypedDict` from `typing`
- [x] Import `StateGraph, END` from `langgraph.graph`
- [x] Import `types` from `google.genai`
- [x] Import `ClientSession` from `mcp`
- [x] Import from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Confirm `MAX_AI_CALLS = 4` is already defined

## Step 3: Define the state TypedDict
- [x] Create `class AgentState(TypedDict):` with fields:
  - `conversation: list[types.Content]` - the growing conversation
  - `tools: list[dict]` - MCP tools list
  - `session: ClientSession` - MCP session
  - `asker_id: str` - who is asking
  - `ai_calls: int` - count of model calls
  - `steps: list[dict]` - what happened, in order
  - `tool_results: list[dict]` - tool data collected
  - `reply: str` - final text answer
  - `input_tokens: int` - summed input tokens
  - `output_tokens: int` - summed output tokens
  - `total_tokens: int` - summed total tokens
  - `pending_tool_calls: list` - tool calls from last model response

## Step 4: Implement model_step(state)
- [x] Call `result = await call_model(state["conversation"], state["tools"])`
- [x] Append `result["content"]` to `state["conversation"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Add `result["usage_metadata"]` tokens to state counters
- [x] If `result["text"]` is not empty, set `state["reply"] = result["text"]`
- [x] Save `state["pending_tool_calls"] = result["tool_calls"]`
- [x] Return updated state

## Step 5: Implement tool_step(state)
- [x] Create empty list `calls_and_results = []`
- [x] For each tool call in `state["pending_tool_calls"]`:
  - Record start time
  - Try to call `result = await call_tool(state["session"], call.name, call.args, state["asker_id"])`
  - Catch exceptions and save as result
  - Calculate elapsed time
  - Append `tool_step(call.name, result, elapsed)` to `state["steps"]`
  - Append `{"name": call.name, "data": result}` to `state["tool_results"]`
  - Append `(call, result)` to `calls_and_results`
- [x] Create tool reply: `reply_content = tool_reply(calls_and_results)`
- [x] Append reply_content to `state["conversation"]`
- [x] Clear `state["pending_tool_calls"] = []`
- [x] Return updated state

## Step 6: Implement should_continue(state)
- [x] If `state["ai_calls"] >= MAX_AI_CALLS`: return "end"
- [x] If `len(state["pending_tool_calls"]) > 0`: return "tools"
- [x] Else: return "end"

## Step 7: Build and run the StateGraph
- [x] In `answer()`, get tools: `tools = await list_tools(session)`
- [x] Create initial state dict with all fields initialized:
  - `conversation` with user's message
  - `tools`, `session`, `asker_id` from parameters
  - Counters at 0, empty lists
- [x] Create graph: `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model", model_step)`, `graph.add_node("tools", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model")`
- [x] Add conditional edge: `graph.add_conditional_edges("model", should_continue, {"tools": "tools", "end": END})`
- [x] Add edge back: `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`
- [x] Run: `final_state = await app.ainvoke(initial_state)`
- [x] Extract and return dict with required fields: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`

## Step 8: Run initial tests
- [x] Run `uv run pytest tests/test_module3b.py -v` to see detailed results
- [x] Fix any errors found
- [x] Run the ask.py tests from success criteria

## Step 9: Run final checks
- [x] Run `uv run check.py`
- [x] Fix any formatting or lint issues

---

**Explanation for the student:**

The guard is straightforward: use a regex to find staff IDs in the text, then check if any don't match the asker. Regex is the right tool here because staff IDs follow a strict format.

The agent is a state machine built with LangGraph. Think of it like a flowchart:
1. Start at "model" node: ask Gemini, it either answers or requests tools
2. Routing decision: if tools requested and under 4 calls, go to "tools" node; otherwise end
3. At "tools" node: call each tool, collect results
4. Go back to "model" node with tool results

LangGraph enforces that state changes happen only inside nodes (model_step and tool_step). The routing function (should_continue) only reads state and decides where to go next—it can't change state. This design prevents bugs where state updates get lost.

The key insight: the conversation list grows with each turn. After the model's response, we append its Content. After tool calls, we append the tool reply Content. Gemini needs to see the whole conversation, including its own previous thoughts, to maintain context in the loop.
