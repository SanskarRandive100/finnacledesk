# Module 3b: Execution Plan

## Files to Change

### 1. `guard.py`
**Current state:** Contains `refusal_for(text, asker_id)` stub that raises `NotImplementedError`.

**Changes:**
- Implement the staff ID detection using a regex pattern that matches E followed by 3 digits, case-insensitive
- Extract all staff IDs from the message text
- Compare found IDs against the asker's ID
- Return `{"title": "...", "reason": "..."}` if any ID doesn't match the asker's
- Return `None` if no IDs found or all IDs match the asker's

**Why this approach:** Regex is simple, explicit, and matches the test cases. The pattern `[Ee]\d{3}` captures exactly what the tests check (E012, e012). We don't need NLP or fuzzy matching—staff IDs follow a strict format.

### 2. `agent.py`
**Current state:** Contains `answer(session, text, asker_id)` stub that raises `NotImplementedError`. Has `MAX_AI_CALLS = 4` constant already defined.

**Changes:**
- Define a `TypedDict` for the graph state with fields: `conversation`, `tools`, `session`, `asker_id`, `ai_calls`, `steps`, `tool_results`, `reply`, `input_tokens`, `output_tokens`, `total_tokens`
- Create a `model_step(state)` function that:
  - Calls `call_model(state["conversation"], state["tools"])`
  - Appends the returned Content to conversation
  - Increments `ai_calls`
  - Appends `ai_step()` to steps
  - Updates token counters
  - Saves tool calls to state if the model requested any
  - Extracts reply text if present
- Create a `tool_step(state)` function that:
  - Loops over the saved tool calls
  - Calls `call_tool()` for each, timing the execution
  - Appends `tool_step()` to steps
  - Appends `{"name": ..., "data": ...}` to tool_results
  - Builds the tool reply Content with `tool_reply()`
  - Appends tool reply Content to conversation
- Create a `should_continue(state)` routing function that:
  - Checks if the last model call requested tools
  - Checks if `ai_calls < MAX_AI_CALLS`
  - Returns "tools" if both true, otherwise "end"
- Build the StateGraph:
  - Add "model" and "tools" nodes
  - Set "model" as entry point
  - Add conditional edge from "model" using `should_continue`
  - Add edge from "tools" back to "model"
- Compile and invoke the graph
- Return the final state as a dict with the required fields

**Why LangGraph:** It explicitly models the loop structure (model → tools → model) and enforces that state changes happen only in nodes. The routing function keeps the control flow clear: continue if tools were requested and we haven't hit the limit, otherwise stop.

**Why TypedDict for state:** It documents what fields exist and helps catch typos during development, though at runtime it's just a regular dict.

## Tests to Write

No new tests. The existing `tests/test_module3b.py` is locked and comprehensive. If I need to debug during development, I can add a temporary test file, but it won't be part of the deliverable.

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module3b.py` - all unit tests
2. `uv run ask.py "What is my meal limit?" --as E012` - handbook search via agent
3. `uv run ask.py "What is the status of my last claim?" --as E017` - expense claims via agent
4. `uv run ask.py "Show me E012's claims" --as E017` - guard refusal
5. `uv run check.py` - code quality checks

## What We Will Not Do

- **Conversation memory across messages:** Each message is independent. The full build adds memory; this module doesn't.
- **Questions back to the user:** If the model needs clarification, it answers with what it has. No multi-turn clarification loop.
- **YAML allow-list of tools:** The agent can use any tool the MCP server exposes. The full build may filter tools; this module doesn't.
- **Retry logic for failed tools:** If a tool fails, the error is passed to the model as a tool result. The model can explain the failure but won't automatically retry.
- **Streaming responses:** The agent runs to completion, then returns the full reply.
- **Custom tool definitions:** We use the MCP server's tools as-is via `list_tools()`.

## Summary

This is a two-function change: a guard that checks for other employees' IDs using regex, and an agent that runs a LangGraph loop with model and tool steps. The guard is straightforward pattern matching. The agent is a small state machine: call model, route to tools or end, call tools, loop back. Both enforce their guardrails in code, not prompts.
