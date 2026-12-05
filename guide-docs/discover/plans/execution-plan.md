# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py` (modify)
Fill the body of the `call_gemini()` function (currently raises `NotImplementedError`).

**What changes:**
- Add a helper function `_make_gemini_call()` that wraps the actual API call with tenacity's retry decorator
- Implement the `call_gemini()` function body to:
  - Measure the start time
  - Call the helper function (which handles retries automatically)
  - Extract the reply text from the response
  - Extract token counts from `usage_metadata`
  - Calculate duration
  - Return the dict with reply, usage_metadata, and duration
  - Handle the case where all retries fail by raising `GeminiAPIError`

**What stays the same:**
- All imports at the top
- The `MODEL_NAME` constant
- The `GeminiAPIError` class definition
- The `@traceable` decorator line above `call_gemini()`
- The function signature of `call_gemini()`

## Tests to Write

No new test files needed. The existing `tests/test_module1.py` is locked and contains all the tests we need:
- `test_it_returns_the_answer` - checks the reply field
- `test_it_returns_the_real_token_counts` - checks token counts match response
- `test_it_sends_the_question_and_the_instruction` - checks correct parameters sent
- `test_it_reports_how_long_the_call_took` - checks duration is tracked
- `test_a_failure_is_retried` - checks retry happens on failure
- `test_it_gives_up_after_three_attempts` - checks exactly 3 attempts before giving up
- `test_live_gemini_answers` - live test (skipped unless RUN_LIVE=1)

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module1.py` - all unit tests (live test skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` - integration test through CLI
3. `uv run check.py` - all setup and integration checks
4. Manual test through web UI: `POST /api/chat` endpoint (via check.py)

## What We Will Not Do

- **Not changing** any other files: `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py` all stay exactly as they are
- **Not adding** new dependencies to `pyproject.toml` (all needed libraries are already imported)
- **Not implementing** conversation history (that's Module 3)
- **Not implementing** image handling (that's Module 2)
- **Not implementing** tools/function calling (that's Module 4)
- **Not adding** new configuration or environment variables
- **Not optimizing** or refactoring existing code outside of `call_gemini()`

## Implementation Order

1. Create the helper function `_make_gemini_call()` with the `@retry` decorator
2. Implement the main `call_gemini()` function body
3. Run the unit tests to verify correctness
4. Run the integration tests to verify end-to-end flow
5. Run all checks to verify the system is working

## Estimated Size

This is a small, focused change:
- Approximately 30-40 lines of new code in one function
- One file modified
- No new files created
- No dependencies added
