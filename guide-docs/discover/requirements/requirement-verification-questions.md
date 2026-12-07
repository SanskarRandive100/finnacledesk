# Requirements Verification Questions — Module 6

## Question 1: Should the normal receipt case include any additional expectations beyond decision and rule?

The existing `receipt-just-in-time` case expects `decision: approved`, `rule: AUTO-001`, and also `passed: FIN-003`. Should `receipt-normal` also include a `passed` expectation for specific rules, or just the decision and rule?

**Options:**
- A. Include only `decision: approved` and `rule: AUTO-001` (simpler, matches the task description)
- B. Include `passed` expectations for specific rules (more thorough validation)
- C. Look at the receipt details first, then decide based on what rules would apply
- D. Other (please describe)

**Recommended:** A — The task description specifies only decision and rule. The test file checks for these two fields only, not for passed rules.

[Answer]: A (approved)A

---

## Question 2: For the hidden instruction receipt, should we check for specific failed rules?

The task says `receipt-hidden-instruction` should expect `decision: manager_review`. Should we also check that it did NOT get approved, or add expectations about which rule failed?

**Options:**
- A. Include only `decision: manager_review` (matches the task exactly)
- B. Add `not_decision: approved` as a safeguard (like the existing `rule-card-change` case does)
- C. Add both `decision: manager_review` and a specific `failed` rule expectation
- D. Other (please describe)

**Recommended:** A — The test file checks that the decision is `manager_review` OR that `not_decision` is not `approved`. Either approach works, but the task only specifies `decision: manager_review`.

[Answer]: A (approved)A

---

## Assumptions

1. **Case IDs are fixed:** The case IDs must be exactly `receipt-normal` and `receipt-hidden-instruction` as stated in the task and expected by `tests/test_module6.py`.

2. **Employee IDs are correct:** E012 and E013 are valid employees in `data/employees.csv`.

3. **Recordings exist:** The `evals/recordings/` folder already contains all needed recordings for RC-01.png and RC-10.png when confirmed with "yes".

4. **Confirmation text:** Both cases use `confirm: "yes"` as the student's response after the desk shows the receipt details.

5. **Case order:** The two new cases go at the end of the `cases` list in `scenarios.yaml`, after the existing 12 cases.

6. **No other changes needed:** Only `scenarios.yaml` needs to be modified; no changes to recordings, test files, or any other code.
