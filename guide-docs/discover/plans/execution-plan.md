# Execution Plan: Module 3a

## Files to Change

1. **finnacle_mcp_server/server.py**
   - Add `GetMyExpenseClaimsInput` Pydantic model (empty, no fields)
   - Add `get_my_expense_claims()` function with `@mcp.tool()` decorator
   - Read claims from `data/expense_claims.csv`
   - Filter by asker's employee_id
   - Sort by submitted_on descending
   - Return as JSON list

## Tests to Run

1. `uv run pytest tests/test_module3a.py` - all 7 locked tests
2. `uv run tools_check.py --as E017` - verify E017 sees only EXP-0033
3. `uv run tools_check.py --as E012` - verify E012 sees only their claims
4. `uv run check.py` - all existing checks still pass

## What We Will Not Do

- Change mcp_runtime.py (already handles meta correctly)
- Change the test file (locked)
- Change data files (given)
- Build the agent that decides when to call this tool (that's Module 3b)
- Add caching or performance optimization (6 claims total, reads quickly)
