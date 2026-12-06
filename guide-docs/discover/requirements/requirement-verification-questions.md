# Requirements Verification Questions: Module 4

## Questions

### Q1: Order of rule checks
The docstring says "The three rules, in this order" (FIN-001, FIN-003, FIN-008). Should all three checks run every time and be recorded in the checks list, or should we stop at the first failure?

**Options:**
- A. Run all three checks every time and record all results in the checks list
- B. Stop at the first failed check and only record checks up to that point
- C. Only stop early for FIN-008 (duplicate) since the test says "a duplicate wins over the deadline"
- D. Other (please describe)

**Recommended:** A

**Reason:** The test `test_a_claim_that_passes_all_three_rules_is_approved` checks that all three rule_ids appear in the checks list. The phrase "in this order" likely means the order in the checks list and the priority when multiple rules fail (duplicate beats deadline).

[Answer]:A

---

### Q2: Vendor normalization details
The docstring says vendors match "ignoring capitals and extra spaces". Should we:

**Options:**
- A. Convert to lowercase and collapse multiple spaces to one space: `" Cafe  Aroma ".lower().split()` joined back
- B. Convert to lowercase and remove all spaces: `"cafearoma"`
- C. Convert to uppercase and collapse spaces: `"CAFE AROMA"`
- D. Other (please describe)

**Recommended:** A (or C, they're equivalent)

**Reason:** The test example shows `"Cafe  Aroma "` (with trailing space and double space) matching `"CAFE AROMA"`. We need to handle both leading/trailing spaces and internal multiple spaces.

[Answer]:A

---

### Q3: Date comparison method
For the 30-day deadline (FIN-003), should we calculate the age as:

**Options:**
- A. `(today - expense_date).days <= 30` means passes, `> 30` means fails (so day 30 passes, day 31 fails)
- B. Parse the expense_date string as a date object and use the same calculation
- C. Convert both to date objects if not already dates, then compare
- D. Other (please describe)

**Recommended:** C

**Reason:** The docstring says "Compare dates as dates (datetime.date), never as text." The test shows `expense_date="2026-11-09"` (30 days before TODAY of 2026-12-09) passes, and `expense_date="2026-11-08"` (31 days) fails.

[Answer]:C

---

### Q4: Grade not in rule card
When the grade is an empty string `""` or not found in the meal_limit dictionary, should we:

**Options:**
- A. Send to "manager_review" with decided_by ""
- B. Send to "manager_review" with decided_by "FIN-001"
- C. Mark FIN-001 as failed but still check the other rules
- D. Other (please describe)

**Recommended:** A

**Reason:** The docstring says "anything not clearly fine goes to manager_review" and the test `test_no_known_limit_for_the_grade_goes_to_the_manager` expects "manager_review" with decided_by "". This is not a rule failure, it's a case we can't decide automatically.

[Answer]:A

---

### Q5: Check field "checked" content
Each check needs a "checked" field showing "what was compared". What level of detail?

**Options:**
- A. Brief: `"2600 vs limit 2500"`, `"31 days old"`, `"vendor + date in earlier claims"`
- B. Detailed: `"Amount ₹2,600 against meal limit ₹2,500 for grade 3"`, `"Expense date 2026-11-08 is 31 days old (limit: 30 days)"`, `"Vendor 'Cafe Aroma' + date '2026-12-07' found in earlier claims"`
- C. Very brief: `"amount check"`, `"date check"`, `"duplicate check"`
- D. Other (please describe)

**Recommended:** B

**Reason:** The test `test_each_check_says_what_was_compared` only checks that `check["checked"]` is truthy (not empty) and `check["passed"]` is a bool. Detailed output helps humans understand what the code decided and why, which is important for learning about trust and auditability.

[Answer]:B

---

### Q6: Multiple rule failures
If a claim fails both FIN-001 (over limit) and FIN-003 (too old), should decided_by be:

**Options:**
- A. Empty string "" because it goes to manager_review
- B. The first failed rule in order: "FIN-001"
- C. All failed rules: "FIN-001, FIN-003"
- D. Other (please describe)

**Recommended:** A

**Reason:** The docstring says refusals have decided_by "FIN-008" or "FIN-003", but anything else (like over limit) goes to "manager_review" with decided_by "". Only the two date-based refusals (duplicate, deadline) get automatic refusal; everything else needs human judgment.

[Answer]:A

---

## Assumptions

1. **expense_date format:** The claim's `expense_date` arrives as a string in "YYYY-MM-DD" format and needs parsing to `datetime.date`. Earlier claims' `expense_date` may also be strings.

2. **Duplicate check only needs vendor + date:** We don't check if vendor + date + amount match; just vendor + date is enough to be a duplicate.

3. **earlier_claims is for one employee only:** The function receives only the claims already filed by this one employee, so we don't need to filter by employee_id.

4. **Rules dict structure is as shown in the test:** `{"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}` with meal_limit as a dict keyed by grade strings.

5. **Check names:** We'll use clear names like "Meal limit for grade", "30-day deadline", "No duplicate" so a person reading the checks list understands what was checked.
