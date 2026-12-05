# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Create the retry-decorated helper function
- [x] Add `_make_gemini_call()` helper function above `call_gemini()`
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] This function takes `message_text` and `system_instruction` as parameters
- [x] Inside, create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Create the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call and return: `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Add logging: `logger.info()` for attempts, `logger.warning()` for failures (using tenacity callbacks or manual try/except)

**Why separate function:** The `@retry` decorator needs to wrap the actual API call. Putting it on a helper function keeps the main `call_gemini()` clean and lets us measure total duration including retries.

### Step 2: Implement call_gemini() function body
- [x] Remove the `raise NotImplementedError(...)` line
- [x] Record start time: `start_time = time.time()`
- [x] Wrap the helper call in try/except to catch tenacity's final failure
- [x] In the try block, call `response = _make_gemini_call(message_text, system_instruction)`
- [x] Extract reply text: `reply = response.text if hasattr(response, 'text') and response.text else ""`
- [x] Extract usage metadata from response:
  - `usage = response.usage_metadata`
  - `input_tokens = usage.prompt_token_count`
  - `output_tokens = usage.candidates_token_count`
  - `total_tokens = usage.total_token_count`
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Return the dict:
  ```python
  return {
      "reply": reply,
      "usage_metadata": {
          "input_tokens": input_tokens,
          "output_tokens": output_tokens,
          "total_tokens": total_tokens
      },
      "duration": duration
  }
  ```

### Step 3: Handle retry exhaustion
- [x] In the except block, catch the exception from tenacity (when all retries fail)
- [x] Log the final failure: `logger.error("Gemini call failed after 3 attempts")`
- [x] Raise `GeminiAPIError("AI service unavailable after 3 attempts")`

**Why this approach:** By catching the exception after retries are exhausted, we can convert any underlying error into our custom `GeminiAPIError` that the handler knows how to present to users.

### Step 4: Verify the @traceable decorator is preserved
- [x] Confirm the existing `@traceable` line above `call_gemini()` is not modified
- [x] Confirm it still comes after `_make_gemini_call()` and before `call_gemini()`

**Why this matters:** LangSmith's tracing depends on this decorator. It reads the `usage_metadata` from our return dict to calculate costs.

## Technical Details

**Retry configuration explained:**
- `stop_after_attempt(3)` - Maximum 3 calls total (1 initial + 2 retries)
- `wait_exponential(multiplier=1, min=1, max=4)` - Wait time grows exponentially:
  - After 1st failure: wait 1 second (2^0 * 1 = 1, within min=1)
  - After 2nd failure: wait 2 seconds (2^1 * 1 = 2)
  - Would be 4 seconds after 3rd, but we stop at 3 attempts

**Token count extraction:**
- Gemini returns a response object with `usage_metadata` attribute
- This metadata has three fields: `prompt_token_count`, `candidates_token_count`, `total_token_count`
- We rename these to match our API: `input_tokens`, `output_tokens`, `total_tokens`

**Duration measurement:**
- Use `time.time()` before and after the entire try/except block
- This captures the full elapsed time including all retry waits
- Return as a float (seconds with decimals)

## Code Style

- Keep the existing logging format and level
- Use the existing `logger` instance (already configured at module level)
- Follow the existing code style in the file (docstring format, indentation)
- Keep variable names descriptive: `response`, `usage`, `input_tokens`, not abbreviations

## Verification After Each Step

After implementing:
1. Check syntax: Run `uv run pytest tests/test_module1.py --collect-only` to verify no syntax errors
2. Run unit tests: `uv run pytest tests/test_module1.py` 
3. If any test fails, debug before proceeding to the next step
