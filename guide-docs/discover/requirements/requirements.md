# Module 3b: Requirements

## Goal

Add an agent that decides which tools to call, and a guard that refuses questions about other employees' data before any AI call happens. The agent runs a loop: the model decides, the desk calls the tool, the model answers. Two code-enforced guardrails protect privacy and cost.

## Functional Requirements

### FR1: Guard refuses questions about other employees
The guard (`guard.refusal_for()`) detects when a message mentions a staff ID other than the asker's own ID, and refuses it before any AI call or tool call.

**Staff ID pattern:** Case-insensitive match of E followed by exactly 3 digits (E012, e012).

**Refusal logic:** If the message contains any staff ID that is not the asker's, return `{"title": "...", "reason": "..."}` with a clear explanation. If the message contains no staff IDs, or only the asker's own ID, return `None` to let it continue.

**Test:** A message "Show me E012's claims" from E017 is refused with a title and reason. A message "What is the status of my last claim?" from E017 (no ID mentioned) or "Show me E017's claims" from E017 (own ID) is not refused.

### FR2: Agent runs a tool-calling loop
The agent (`agent.answer()`) is a LangGraph `StateGraph` with:
- A **model step** that calls `call_model(conversation, tools)` and updates state with the result
- A **tool step** that calls each requested tool using `call_tool(session, name, arguments, asker_id)` and updates state with results
- A **routing edge** after the model step that goes to the tool step if tools were requested (and the AI call limit hasn't been reached), otherwise ends
- A **return edge** after the tool step that goes back to the model step

The conversation starts with the user's message: `[types.Content(role="user", parts=[types.Part(text=text)])]`. After each model call, append its returned Content to the conversation. After tool calls, append the tool reply Content.

**Test:** A message "What is the status of my last claim?" from E017 calls the model, which asks for `get_my_expense_claims`, the desk calls it, the model answers with "Your last claim, EXP-0033, is pending."

### FR3: Agent stops after 4 AI calls
The agent counts every call to `call_model()` and stops after the 4th call, even if the model is still asking for tools.

**Test:** A fake model that requests tools 100 times is stopped after 4 AI calls. The agent returns whatever reply text it has (possibly empty if the model never gave a text answer).

### FR4: Steps are returned in order
The agent returns a `steps` list with one entry per AI call and one per tool call, in the order they happened. Use `ai_step(number, result)` and `tool_step(name, result, seconds)` from `model_tools.py`.

**Test:** A message that calls a tool once has steps in order: `["ai", "tool", "ai"]`.

### FR5: Usage tokens are summed
The agent returns `ai_calls`, `input_tokens`, `output_tokens` and `total_tokens`, summed over all AI calls in the loop.

**Test:** Two AI calls, each reporting 100 input tokens, 20 output tokens, 120 total tokens, sum to 200 input, 40 output, 240 total.

### FR6: Tool results are collected
The agent returns a `tool_results` list with one entry per tool call: `{"name": tool_name, "data": result}`, where result is the JSON data the tool returned (or the Exception if it failed).

**Test:** A message asking about claims has one entry in `tool_results` with `name="get_my_expense_claims"` and `data` containing a list with `claim_id: "EXP-0033"`.

## Guardrails (enforced in code)

### GR1: Privacy - questions about other employees are refused before AI
The guard runs before the agent. If a message mentions another employee's staff ID, it is refused with no AI call and no tool call. This protects employee data: the model never sees the question, so it can't be tricked into answering it.

**Code enforcement:** `handler.py` calls `guard.refusal_for()` first; if it returns a refusal dict, `handle()` returns immediately with that refusal and a refusal step. The agent is never called.

**Test:** A message "Show me E012's claims" from E017 has steps `["refusal"]` only. The fake model's call count stays at 0.

### GR2: Cost - agent stops after 4 AI calls
The agent keeps an `ai_calls` counter in state. After each call to `call_model()`, the counter increments. The routing edge checks the counter; if it has reached `MAX_AI_CALLS = 4`, the edge goes to END even if the model asked for tools.

**Code enforcement:** The routing function checks `state["ai_calls"] >= MAX_AI_CALLS`. LangGraph enforces the edge's decision.

**Test:** A fake model that never stops asking for tools makes exactly 4 calls, then the agent returns.

## How Requirements Will Be Tested

1. **Unit tests in `tests/test_module3b.py`** (locked, must pass as-is):
   - Guard refuses other employees' IDs, allows own ID or no ID
   - Refused message makes no AI call or tool call
   - Agent calls tool then answers
   - Steps are in order
   - Tokens are summed
   - Agent stops after 4 AI calls
   - Two messages in a row through the chat route (each gets a fresh MCP connection)

2. **Manual tests via `ask.py`**:
   - `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 (handbook search works)
   - `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only (claims tool works, no cross-employee leak)
   - `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI or tool call

3. **Code quality**: `uv run check.py` passes every line (the project's lint and format checks).
