# Requirements Verification Questions - Module 1

Before writing the requirements document, I need to clarify a few details about how `call_gemini()` should behave.

## Question 1: Empty response handling
When Gemini returns a response but with no text (empty answer), how should we handle this?

**A.** Return an empty string "" for the reply field (recommended)  
**B.** Treat it as an error and retry  
**C.** Raise GeminiAPIError  
**D.** Other (please describe)

**Recommended:** A - Return an empty string, as the docstring says `reply: the answer's text ("" if there is none)`, and an empty response is not necessarily a failure.

[Answer]:A

---

## Question 2: Retry behavior specifics
Which exceptions should trigger a retry?

**A.** Only network/connection errors and 5xx server errors (recommended)  
**B.** All exceptions from the Gemini call  
**C.** Specific Google API errors only  
**D.** Other (please describe)

**Recommended:** B - All exceptions, because the tests use a generic `RuntimeError` to simulate failures, and in practice various transient issues can occur.

[Answer]:B

---

## Question 3: Duration measurement
Should the duration include the time spent waiting between retry attempts?

**A.** Yes, include all retry wait time (recommended)  
**B.** No, only measure the actual API call time  
**C.** Other (please describe)

**Recommended:** A - The user cares about total elapsed time for the operation, including waits, as that's what affects their experience.

[Answer]:A

---

## Question 4: GeminiAPIError message content
What should the GeminiAPIError message say after all retries fail?

**A.** A short generic message like "AI service unavailable after 3 attempts" (recommended)  
**B.** Include the last exception's message  
**C.** Include all attempt details  
**D.** Other (please describe)

**Recommended:** A - Short and generic, as `handler.py` will convert it to a user-friendly message anyway.

[Answer]:A

---

## Question 5: Logging during retries
Should we log each retry attempt?

**A.** Yes, log each attempt with logger.warning or logger.info (recommended)  
**B.** No, let tenacity handle it silently  
**C.** Other (please describe)

**Recommended:** A - Useful for debugging, and the existing code uses a logger. We can use `logger.warning` for failures and `logger.info` for retries.

[Answer]:A

---

## Assumptions

Based on the provided code and tests, I'm making these assumptions:

1. **API key validation**: We assume the API key in the environment is valid; we don't pre-validate it before calling Gemini.

2. **Response structure**: We assume Gemini's response always has a `usage_metadata` with the three token count fields (`prompt_token_count`, `candidates_token_count`, `total_token_count`).

3. **Text extraction**: We assume the response has a `.text` attribute that gives us the reply string directly.

4. **Tenacity decorator**: We'll use tenacity's `@retry` decorator with the specified parameters rather than manual retry loops, as it's cleaner and matches the library imports.

5. **System instruction format**: The `system_instruction` parameter is passed as a plain string to `GenerateContentConfig`, not as a structured message object.

6. **Model name**: We use the given `MODEL_NAME` constant exactly as provided.

Please review these assumptions and let me know if any need adjustment.
