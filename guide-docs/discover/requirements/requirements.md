# Requirements - Module 1: Gemini API Call

## Goal
Implement `call_gemini()` in `gemini_client.py` to reliably call Google's Gemini API and return the response with accurate token counts. The function must handle transient failures with automatic retries and track the time taken for each call, so FinnacleDesk can answer employee questions reliably and report real usage costs to LangSmith.

## Functional Requirements

### FR1: Call Gemini API
Call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()` with:
- `model=MODEL_NAME` (the given constant "gemini-3.5-flash-lite")
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** Unit test `test_it_sends_the_question_and_the_instruction` verifies the correct parameters are passed.

### FR2: Return accurate token counts
Read the token counts from the response's `usage_metadata` and return them in the dict as:
- `input_tokens` (from `prompt_token_count`)
- `output_tokens` (from `candidates_token_count`)
- `total_tokens` (from `total_token_count`)

Never estimate or invent token counts. LangSmith calculates cost from these numbers, so they must be real.

**Test:** Unit test `test_it_returns_the_real_token_counts` checks the counts match the response's usage_metadata exactly.

### FR3: Return the reply text
Extract the reply text from the response and return it in the dict as `reply`. If Gemini returns no text, return an empty string `""`.

**Test:** Unit test `test_it_returns_the_answer` checks the reply field contains Gemini's text.

### FR4: Retry on failure
If the API call fails (any exception), retry up to 3 attempts total with exponential backoff:
- Wait 1 second before the 2nd attempt
- Wait 2 seconds before the 3rd attempt
- Maximum wait: 4 seconds

Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

**Test:** Unit test `test_a_failure_is_retried` verifies a single failure triggers a retry that succeeds.

### FR5: Raise GeminiAPIError after exhausting retries
If all 3 attempts fail, raise `GeminiAPIError` with a short message like "AI service unavailable after 3 attempts". The handler will convert this to a friendly user message.

**Test:** Unit test `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising the error.

### FR6: Track total duration
Measure and return the total time taken in seconds (as a float) in the dict as `duration`. Include all retry waits in the duration, so the user knows the real elapsed time.

**Test:** Unit test `test_it_reports_how_long_the_call_took` checks the duration field is a non-negative number.

### FR7: Log retry attempts
Log each failure and retry attempt using the existing logger, so issues can be debugged:
- `logger.warning()` for failures
- `logger.info()` for retry attempts

**Test:** Verified during integration testing with `uv run ask.py` and `uv run check.py`.

## Guardrails

### G1: API key security
The API key is read only from `os.getenv("GEMINI_API_KEY")` (loaded from `.env` by the existing `load_dotenv()` call). The key must never be:
- Printed to console or logs
- Written to any file
- Included in error messages
- Returned in the response dict

**Enforcement:** Code review before commit. The finish stage runs the key check command on staged files to verify no keys are present.

### G2: Preserve existing code
Only the body of `call_gemini()` changes. These must remain untouched:
- The `@traceable` decorator line (LangSmith needs it for cost tracking)
- All imports and constants in `gemini_client.py`
- All given files: `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`
- The locked test file `tests/test_module1.py`

**Enforcement:** Execution plan specifies only `gemini_client.py` changes. Code review checks no other files are modified.

### G3: Real token counts only
Token counts in `usage_metadata` must be read directly from Gemini's response object. Never estimate, calculate, or hardcode them. If the response lacks token counts, the call should fail rather than return fake numbers.

**Enforcement:** Unit test `test_it_returns_the_real_token_counts` asserts the returned counts match the response's usage_metadata exactly. Code review verifies no token estimation logic exists.

## Success Criteria

The module passes when all three checks show real output:

1. **Unit tests pass:** `uv run pytest tests/test_module1.py` - all tests pass (live test skipped without RUN_LIVE=1)
2. **Integration test works:** `uv run ask.py "What is FinnacleDesk?" --as E012` - prints a reply with usage showing real token counts > 0
3. **All checks pass:** `uv run check.py` - every check shows PASS

These verify the function works in isolation, through the CLI, and through the web API.
