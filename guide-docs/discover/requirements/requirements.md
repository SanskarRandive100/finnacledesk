# Requirements: get_my_expense_claims tool

## Goal
Add a tool to the MCP server that returns an employee's own expense claims, ensuring one employee can never see another's claims.

## Functional Requirements

**FR1: Private data access**  
The tool returns only the claims where `employee_id` matches the asker. It reads who is asking from `ctx.request_context.meta.asker_id`, set by the desk's MCP runtime, never from the AI model.

**FR2: Complete claim data**  
Each claim includes all 8 fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are YYYY-MM-DD strings. Amounts are numeric rupees.

**FR3: Newest first**  
Claims are sorted by `submitted_on` descending, so the most recent submission appears first.

**FR4: No model input**  
The tool accepts no arguments. A Pydantic model with no fields enforces this, so the AI model has no way to name an employee.

**FR5: Missing asker handling**  
If `asker_id` is not in the request meta, the tool raises an error: "Unable to identify who is asking for claims".

**FR6: Unknown employee handling**  
If the asker's employee ID is not in the claims file, the tool returns an empty list `[]`.

## Guardrails

**GR1: Identity comes from the system**  
The tool reads `asker_id` with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. This ensures the identity is never under the model's control.

**GR2: No stdout logging**  
The MCP server communicates over stdout. The tool logs to stderr only (via `logging`), so debug messages don't break the connection.

**GR3: Input validation**  
A Pydantic model that accepts no fields checks the input, rejecting any attempt to pass arguments.

## How Requirements Will Be Tested

| Requirement | Test Method |
|-------------|-------------|
| FR1: Private data | `test_an_employee_sees_only_their_own_claims()` - E017 sees only EXP-0033 |
| FR2: Complete data | `test_each_claim_has_the_described_fields()` - all 8 fields present, date format checked |
| FR3: Newest first | `test_claims_come_newest_first()` - E012's claims ordered [EXP-0031, EXP-0027] |
| FR4: No input | `test_the_tool_takes_no_inputs()` - inputSchema has no properties |
| FR5: Missing asker | `test_a_call_with_no_asker_is_refused()` - error contains "asker" |
| FR6: Unknown employee | `test_an_unknown_employee_gets_no_claims()` - E999 gets [] |
| GR1: System identity | Tests call with asker_id in meta, never in arguments |
| GR2: No stdout | Server starts and responds (stdout not broken) |
| GR3: Input validation | Pydantic model rejects unexpected fields |
