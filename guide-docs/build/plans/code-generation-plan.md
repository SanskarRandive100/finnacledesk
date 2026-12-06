# Code Generation Plan: Module 4

## Steps

### 1. Parse and normalize input data
- [x] Parse claim's `expense_date` from string "YYYY-MM-DD" to `datetime.date` object
- [x] Extract `max_age_days` from rules dict
- [x] Extract `meal_limit` dict from rules dict
- [x] Get claim's employee_id, grade, vendor, amount

### 2. Build duplicate detection set
- [x] Create empty set for (vendor, date) pairs
- [x] Loop through earlier_claims list
- [x] For each earlier claim: normalize vendor (lowercase, collapse whitespace), parse expense_date to date
- [x] Add (normalized_vendor, date) tuple to set

### 3. Check FIN-001: Meal limit
- [x] Look up grade in meal_limit dict
- [x] If grade not found: mark check as failed, record what was checked
- [x] If grade found: compare amount <= limit, mark passed/failed
- [x] Build check dict with rule_id="FIN-001", name="Meal limit for grade", checked description, passed boolean
- [x] Add check to checks list

### 4. Check FIN-003: Deadline
- [x] Calculate age in days: (today - expense_date).days
- [x] Compare age <= max_age_days (30)
- [x] Build check dict with rule_id="FIN-003", name="30-day deadline", checked description showing age and limit, passed boolean
- [x] Add check to checks list

### 5. Check FIN-008: Duplicate
- [x] Normalize current claim's vendor (same method as step 2)
- [x] Check if (normalized_vendor, expense_date) is in the set from step 2
- [x] If in set: mark passed=False (duplicate found)
- [x] If not in set: mark passed=True (not a duplicate)
- [x] Build check dict with rule_id="FIN-008", name="No duplicate", checked description, passed boolean
- [x] Add check to checks list

### 6. Determine decision and decided_by
- [x] If FIN-008 failed (duplicate): return decision="refused", decided_by="FIN-008"
- [x] Else if FIN-003 failed (deadline): return decision="refused", decided_by="FIN-003"
- [x] Else if all three checks passed: return decision="approved", decided_by="AUTO-001"
- [x] Else (FIN-001 failed or grade unknown): return decision="manager_review", decided_by=""

### 7. Return result dict
- [x] Build and return dict with keys: decision, decided_by, checks

### 8. Run tests and verify
- [x] Run `uv run pytest tests/test_module4.py` and confirm all 11 tests pass
- [x] Run `uv run pytest` and confirm all tests pass
- [x] Run integration test with RC-14 receipt and confirm approval
- [x] Run `uv run check.py` and confirm no linter/type errors
