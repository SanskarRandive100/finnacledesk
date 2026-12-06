# Module 3b: Requirements Verification Questions

Please answer each question below. Mark your chosen option and add any notes after `[Answer]:`.

---

## Question 1: Staff ID pattern matching
When detecting another employee's staff ID in the guard, should the pattern match:
- **A. Exact format only: capital E followed by exactly 3 digits (E012, E017) ✓ RECOMMENDED**
- B. Flexible format: E followed by 2-4 digits (E12, E012, E0012)
- C. With optional separators: E-012, E_012, E 012
- D. Other (please describe)

**Why A:** The existing employees.csv and test examples use exactly 3 digits. Matching more patterns risks false positives (like "section E12" in a document).

[Answer]:A

---

## Question 2: Case sensitivity for staff IDs
The guard should treat staff IDs as:
- **A. Case-insensitive: both E012 and e012 are recognized ✓ RECOMMENDED**
- B. Case-sensitive: only E012 (capital E) is recognized
- C. Other (please describe)

**Why A:** The test explicitly checks both "E012's claims" and "e012's claims". People naturally type in lower case.

[Answer]:A

---

## Question 3: Multiple staff IDs in one message
If someone asks "Compare E012's claims with E017's claims", the guard should:
- **A. Refuse if ANY mentioned ID is not the asker's ✓ RECOMMENDED**
- B. Refuse only if ALL mentioned IDs are not the asker's
- C. Extract the main subject ID using NLP
- D. Other (please describe)

**Why A:** Simplest and safest. If any ID doesn't match the asker, refuse. This protects other employees' data.

[Answer]:A

---

## Question 4: Agent loop termination
The agent should stop after 4 AI calls. This count includes:
- **A. All calls to call_model(), including the initial call and any after tool execution ✓ RECOMMENDED**
- B. Only the calls after the first one
- C. Only calls that request tools (not the final answer)
- D. Other (please describe)

**Why A:** The test checks `model.calls <= 4` and the constant is named `MAX_AI_CALLS = 4`, meaning total calls, not iterations.

[Answer]:A

---

## Question 5: LangGraph state management
The agent's state dict should contain at minimum:
- **A. conversation (list of Content), ai_calls (int), steps (list), tool_results (list), reply (str), tokens (dict) ✓ RECOMMENDED**
- B. Only conversation and ai_calls
- C. All of A plus intermediate tool call objects
- D. Other (please describe)

**Why A:** The return dict needs reply, steps, ai_calls, tokens and tool_results. These must be built up in state as the graph runs.

[Answer]:A

---

## Question 6: Tool execution error handling
If a tool call fails (raises an exception), the agent should:
- **A. Pass the error to the model as a tool result, let it decide how to respond ✓ RECOMMENDED**
- B. Stop immediately and return an error to the user
- C. Retry the tool call once
- D. Other (please describe)

**Why A:** `tool_step()` already handles exceptions, and `tool_reply()` accepts Exception objects. The model can explain the failure or try another approach.

[Answer]:A

---

## Assumptions

1. **Staff ID format**: IDs in the system follow the pattern E + 3 digits (E012, E017, etc.) as shown in employees.csv.

2. **Guard runs before agent**: handler.py already calls the guard first, so we only need to implement the detection logic.

3. **Model helpers are correct**: model_tools.py is given and working; we call its functions as documented.

4. **LangGraph version**: langgraph 1.2.16 is pinned and correct (I will not check PyPI unless you ask).

5. **No conversation memory**: This module builds a stateless agent; each message is independent.

6. **Testing infrastructure works**: The fake model in the test file correctly simulates Gemini's behavior.

---

Please fill in your answers above, then I'll write the requirements document.
