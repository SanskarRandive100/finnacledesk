# Execution Plan: Module 4

## Files to Change

### 1. `claim_rules.py` (modify)
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of the three rules. The function signature and docstring stay as given.

**Changes:**
- Parse expense_date from string to `datetime.date` object
- Build a set of (normalized_vendor, date) tuples from earlier_claims for O(1) duplicate lookup
- Check FIN-001: amount <= meal_limit for grade (if grade exists in rules)
- Check FIN-003: (today - expense_date).days <= max_age_days
- Check FIN-008: (normalized_vendor, expense_date) not in earlier_claims set
- Build checks list with rule_id, name, checked description, and passed boolean for each rule
- Determine decision and decided_by based on which checks passed/failed
- Return the result dict

## Tests to Write

No new test files. The locked tests in `tests/test_module4.py` cover all requirements:
- All three rules pass → approved with AUTO-001
- Exactly at limit passes, one over goes to manager
- Different limits for different grades
- Unknown grade goes to manager
- 30 days passes, 31 days refused with FIN-003
- Duplicate refused with FIN-008, with vendor normalization (capitals and spaces)
- Same vendor different date is not duplicate
- Duplicate beats deadline in priority
- Each check records what was compared

## What We Will Not Do

- Change any given files (`claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, `tests/test_module4.py`)
- Add caching or optimization beyond the single set built from earlier_claims
- Add logging or external side effects (the function is pure)
- Handle currency conversion or date timezone complexity (not in scope)
- Validate input data format (the caller ensures valid structure)

## Success Criteria

1. `uv run pytest tests/test_module4.py` — all 11 tests pass
2. `uv run pytest` — all tests including earlier modules pass
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — returns "Approved automatically (AUTO-001)"
4. `uv run check.py` — passes (no linter or type errors)
