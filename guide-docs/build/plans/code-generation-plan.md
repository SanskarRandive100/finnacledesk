# Code Generation Plan: Module 3a

This plan builds the `get_my_expense_claims` tool in `finnacle_mcp_server/server.py`.

## Steps

- [x] **Step 1:** Add the `GetMyExpenseClaimsInput` Pydantic model with no fields (empty class body or `pass`)

- [x] **Step 2:** Add the `get_my_expense_claims()` function with `@mcp.tool()` decorator and proper docstring describing what it returns, field formats (dates YYYY-MM-DD, amounts in rupees), and that it takes no input

- [x] **Step 3:** Inside the function, read the asker with `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`

- [x] **Step 4:** If asker_id is None, raise an error: "Unable to identify who is asking for claims"

- [x] **Step 5:** Validate the empty input using the Pydantic model (even though it has no fields, this enforces the schema)

- [x] **Step 6:** Read `data/expense_claims.csv` using Python's csv module with DictReader

- [x] **Step 7:** Filter claims where `employee_id == asker_id`

- [x] **Step 8:** Sort filtered claims by `submitted_on` descending (newest first)

- [x] **Step 9:** Convert amount field from string to int for each claim

- [x] **Step 10:** Return the claims list as JSON using `json.dumps(claims, ensure_ascii=False)`

- [x] **Step 11:** Add logging statement using `logger.info()` to log who called the tool (write to stderr, not stdout)

- [x] **Step 12:** Run `uv run pytest tests/test_module3a.py` and verify all tests pass

- [x] **Step 13:** Run `uv run tools_check.py --as E017` and verify it lists EXP-0033 only

- [x] **Step 14:** Run `uv run tools_check.py --as E012` and verify it lists only E012's claims in correct order

- [x] **Step 15:** Run `uv run check.py` and verify all checks pass
