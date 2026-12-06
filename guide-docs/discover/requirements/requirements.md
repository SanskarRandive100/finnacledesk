# Requirements: Module 4 — Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate an expense claim based on three business rules applied in plain Python. The function must be pure (no AI calls, no files, no database, no clock) so it can be tested reliably and can't be manipulated by prompt injection.

## Functional Requirements

### FR1: Apply three rules in order
The function checks FIN-001 (meal limit by grade), FIN-003 (30-day deadline), and FIN-008 (no duplicate). All three checks run every time and each result is recorded in the checks list, but the decision priority is: duplicate refusal beats deadline refusal beats manager review beats approval.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved` confirms all three rule IDs appear in checks and all pass for an approved claim.

### FR2: FIN-001 Meal limit by grade
A claim's amount must be at or under the meal limit for the employee's grade. Grade "1" allows up to ₹1,500, "2" up to ₹2,000, "3" up to ₹2,500. If the grade is not in the rules dict (including empty string ""), the check fails but the decision is "manager_review" not "refused", because we can't decide automatically.

**Test:** `test_exactly_at_the_meal_limit_passes` (₹2,500 for grade 3 passes), `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` (₹2,501 fails and goes to manager), `test_the_limit_depends_on_the_grade` (₹1,800 fails for grade 1, passes for grade 2), `test_no_known_limit_for_the_grade_goes_to_the_manager` (empty grade goes to manager).

### FR3: FIN-003 Thirty-day deadline
The expense_date must be at most 30 calendar days before today. Parse both dates as `datetime.date` objects and calculate `(today - expense_date).days`. If the result is 30 or less, the check passes. If 31 or more, the claim is refused with decided_by "FIN-003".

**Test:** `test_thirty_days_old_passes` (2026-11-09 is 30 days before 2026-12-09, passes), `test_thirty_one_days_old_is_refused_by_fin_003` (2026-11-08 is 31 days, refused with FIN-003).

### FR4: FIN-008 No duplicate
A claim is a duplicate if an earlier claim by this employee has the same vendor and expense_date. Vendor comparison ignores capitals and extra spaces: normalize by converting to lowercase and collapsing whitespace. Build a set of `(normalized_vendor, date)` tuples from earlier_claims once, then each duplicate check is a single lookup. If a duplicate is found, refuse with decided_by "FIN-008".

**Test:** `test_a_duplicate_is_refused_by_fin_008` (vendor "Cafe  Aroma " with trailing space and double internal space matches earlier "CAFE AROMA"), `test_same_vendor_on_another_day_is_not_a_duplicate` (same vendor, different date passes), `test_a_duplicate_wins_over_the_deadline` (a claim that is both duplicate and too old is refused with FIN-008, not FIN-003).

### FR5: Decision and decided_by
Return `{"decision": str, "decided_by": str, "checks": list}`. Decision is one of "approved", "refused", or "manager_review". If FIN-008 fails, refuse with "FIN-008". Else if FIN-003 fails, refuse with "FIN-003". Else if all three checks pass, approve with "AUTO-001". Otherwise (any other check failed or unknown grade), manager_review with decided_by "".

**Test:** All tests check decision and decided_by together.

### FR6: Checks list
Each check is a dict with `{"rule_id": str, "name": str, "checked": str, "passed": bool}`. The "checked" field describes what was compared in enough detail that a person reading the log can understand the decision: for example "Amount ₹2,600 against meal limit ₹2,500 for grade 3", "Expense date 2026-11-08 is 31 days old (limit: 30 days)", "Vendor 'Cafe Aroma' + date '2026-12-07' found in earlier claims".

**Test:** `test_each_check_says_what_was_compared` confirms each check has a truthy "checked" string and a boolean "passed".

## Guardrails

**G1: Pure function**  
No AI call, no file read, no database query, no `datetime.now()` inside `decide_claim()`. Everything the function needs arrives as arguments. This ensures the function is deterministic and testable, and immune to prompt injection.  
**How enforced:** Code review and the fact that the locked tests pass without any setup (no API key, no database).

**G2: Only claim_rules.py changes**  
The given files (`claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`) and the locked test file `tests/test_module4.py` are not modified.  
**How enforced:** Code review and execution plan lists only `claim_rules.py`.

**G3: Safe when grade is unknown**  
If the employee's grade is not in the meal_limit dict, the claim goes to "manager_review", never to "approved". We don't approve something we can't verify.  
**How enforced:** Explicit check in code: if grade not in rules["meal_limit"], mark FIN-001 as failed and decision becomes "manager_review".

**G4: Duplicates found efficiently**  
Build the set of (vendor, date) pairs once before checking, so each duplicate check is O(1) lookup instead of O(n) scan. This scales to hundreds of earlier claims without slowing down.  
**How enforced:** Code uses a set built from earlier_claims at the start of the function.

## Testing

- **Unit tests:** `uv run pytest tests/test_module4.py` must pass all 11 tests covering pass/fail for each rule, edge cases (exactly at limit, 30 vs 31 days), grade dependency, duplicate detection with normalization, and priority (duplicate beats deadline).
- **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` returns "Approved automatically (AUTO-001)".
- **Regression:** `uv run pytest` passes all tests from earlier modules.
- **Quality:** `uv run check.py` (ruff linter and type checker) passes every line.
