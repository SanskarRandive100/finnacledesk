# Requirements Verification Questions - Module 3a

## Question 1: Return format for dates and amounts
The tool will return expense claims with dates and amounts. Which format should we use?

**Options:**
- A. Dates as ISO strings (YYYY-MM-DD), amounts as numeric rupees (e.g., 4200)
- B. Dates as ISO strings (YYYY-MM-DD), amounts as strings with currency symbol (e.g., "₹4,200")
- C. Dates as timestamps, amounts as numeric rupees
- D. Other (please describe)

**Recommended:** A - The test file expects dates like "2026-12-07" (string format), and amounts are easier to work with as numbers. The description will note they're in rupees.

**Reason:** JSON parsers handle numbers naturally, and the AI model can format them as needed in replies.

[Answer]:A

---

## Question 2: Should the tool return all claim fields or only key fields?
The CSV has: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on.

**Options:**
- A. Return all fields from the CSV exactly as they are
- B. Return only: claim_id, expense_date, vendor, category, amount, status
- C. Return all fields but exclude decided_by (internal field)
- D. Other (please describe)

**Recommended:** A - The test checks for all 8 fields, including employee_id, submitted_on, and decided_by.

**Reason:** The test `test_each_claim_has_the_described_fields()` explicitly checks for all 8 fields.

[Answer]:A

---

## Question 3: Error message for missing asker
When someone calls the tool without an asker_id in the request meta, what error should we raise?

**Options:**
- A. Generic: "Invalid request"
- B. Specific: "No asker_id in request meta"
- C. User-friendly: "Unable to identify who is asking for claims"
- D. Other (please describe)

**Recommended:** C - Clear enough for debugging but doesn't expose internal implementation details.

**Reason:** The test checks that the error message contains "asker" (case-insensitive), so option C meets that requirement while being clear.

[Answer]:C

---

## Question 4: Empty result for unknown employee
If someone asks as employee E999 (not in employees.csv), should the tool:

**Options:**
- A. Return an empty list []
- B. Raise an error "Unknown employee"
- C. Return null
- D. Other (please describe)

**Recommended:** A - Return an empty list, which is a valid "no claims found" result.

**Reason:** The test `test_an_unknown_employee_gets_no_claims()` expects an empty list, not an error.

[Answer]:A

---

## Assumptions

1. **CSV file location**: The expense_claims.csv file is at `data/expense_claims.csv` relative to the project root.

2. **CSV parsing**: We'll use Python's standard `csv` module to read the claims file.

3. **Sort order**: "Newest first" means sorting by `submitted_on` in descending order (most recent submission first).

4. **No authentication beyond asker_id**: The tool trusts that mcp_runtime.py correctly identifies the asker; the tool doesn't validate that the asker_id exists in employees.csv.

5. **Case sensitivity**: Employee IDs are case-sensitive (E017, not e017).

6. **Field names**: The JSON output will use the exact CSV column names as keys (claim_id, employee_id, etc., with underscores).

