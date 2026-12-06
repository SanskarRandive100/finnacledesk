"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 1: Parse and normalize input data
    expense_date = date.fromisoformat(claim["expense_date"])
    max_age_days = rules["max_age_days"]
    meal_limit = rules["meal_limit"]
    grade = claim["grade"]
    vendor = claim["vendor"]
    amount = claim["amount"]
    
    # Step 2: Build duplicate detection set
    def normalize_vendor(v: str) -> str:
        """Normalize vendor by converting to lowercase and collapsing whitespace."""
        return " ".join(v.lower().split())
    
    earlier_set = set()
    for earlier in earlier_claims:
        earlier_vendor_normalized = normalize_vendor(earlier["vendor"])
        earlier_date = date.fromisoformat(earlier["expense_date"]) if isinstance(earlier["expense_date"], str) else earlier["expense_date"]
        earlier_set.add((earlier_vendor_normalized, earlier_date))
    
    checks = []
    
    # Step 3: Check FIN-001: Meal limit
    grade_limit = meal_limit.get(grade)
    if grade_limit is None:
        # No limit known for this grade
        fin001_passed = False
        fin001_checked = f"Grade '{grade}' not found in meal limits"
    else:
        fin001_passed = amount <= grade_limit
        if fin001_passed:
            fin001_checked = f"Amount ₹{amount:,.2f} at or under meal limit ₹{grade_limit:,.2f} for grade {grade}"
        else:
            fin001_checked = f"Amount ₹{amount:,.2f} over meal limit ₹{grade_limit:,.2f} for grade {grade}"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    })
    
    # Step 4: Check FIN-003: Deadline
    age_days = (today - expense_date).days
    fin003_passed = age_days <= max_age_days
    if fin003_passed:
        fin003_checked = f"Expense date {expense_date} is {age_days} days old (limit: {max_age_days} days)"
    else:
        fin003_checked = f"Expense date {expense_date} is {age_days} days old, exceeds limit of {max_age_days} days"
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "30-day deadline",
        "checked": fin003_checked,
        "passed": fin003_passed
    })
    
    # Step 5: Check FIN-008: Duplicate
    vendor_normalized = normalize_vendor(vendor)
    is_duplicate = (vendor_normalized, expense_date) in earlier_set
    fin008_passed = not is_duplicate
    
    if is_duplicate:
        fin008_checked = f"Vendor '{vendor}' + date '{expense_date}' found in earlier claims"
    else:
        fin008_checked = f"Vendor '{vendor}' + date '{expense_date}' not in earlier claims"
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "No duplicate",
        "checked": fin008_checked,
        "passed": fin008_passed
    })
    
    # Step 6: Determine decision and decided_by
    if not fin008_passed:
        # Duplicate: refused with FIN-008
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        # Deadline: refused with FIN-003
        decision = "refused"
        decided_by = "FIN-003"
    elif fin001_passed and fin003_passed and fin008_passed:
        # All three pass: approved
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        # FIN-001 failed or grade unknown: manager review
        decision = "manager_review"
        decided_by = ""
    
    # Step 7: Return result dict
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
