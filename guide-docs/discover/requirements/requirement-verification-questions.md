# Module 5: Requirement Verification Questions

Before I write the requirements, I want to confirm a few details about how the four functions should work together. These questions help me understand edge cases and error handling.

---

## Q1: Token format validation order
When `check_token()` finds a malformed token (wrong number of dots, bad claim ID format, non-digit expiry, or signature not 64 hex characters), should it return "invalid" immediately, or should it still check the signature against whatever it parsed?

**A)** Return "invalid" immediately without checking the signature (recommended)  
**B)** Always compute and compare the signature, even for malformed tokens  
**C)** Check the signature only if the first three parts parse correctly  
**D)** Other (please describe)

**Why I recommend A:** Checking the signature of a malformed token wastes time and could be used for timing attacks. The docstring says "wrong form" is one reason for "invalid".

[Answer]: A

---

## Q2: Empty or whitespace-only tokens
The test file has a test for empty string `""` and `"nonsense"`, but what about tokens that are only whitespace, like `"   "` or tokens with leading/trailing whitespace?

**A)** Treat whitespace-only tokens as "invalid" (recommended)  
**B)** Strip whitespace from the token before checking it  
**C)** Reject any token with whitespace as "invalid"  
**D)** Other (please describe)

**Why I recommend A:** `approvals.py` already calls `.strip()` on the token before passing it to `links.check_token()`, so we'll receive trimmed input. Any empty result after stripping should be invalid.

[Answer]: A

---

## Q3: Claim ID format enforcement
The docstring says "claim IDs look like EXP-0035". Should `check_token()` enforce this exact pattern (EXP- followed by digits)?

**A)** Yes, validate the pattern `EXP-\d+` (recommended)  
**B)** No, accept any non-empty claim_id from the token  
**C)** Accept EXP- or any other three letters followed by dash and digits  
**D)** Other (please describe)

**Why I recommend A:** The pattern in `approvals.py` is `TOKEN_PATTERN = re.compile(r"(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})")`, which enforces this format. The test suite also uses only EXP-#### format.

[Answer]: A

---

## Q4: Expiry timestamp range
Should `check_token()` validate that the expiry timestamp is a reasonable value (e.g., between 0 and some maximum), or just check that it's parseable as an integer?

**A)** Just check it's digits and parseable as an integer (recommended)  
**B)** Also check it's positive (greater than 0)  
**C)** Also check it's within a reasonable range (e.g., not more than 100 years in future)  
**D)** Other (please describe)

**Why I recommend A:** The docstring says "the expiry is digits"; the comparison with `now` will handle whether it's expired. Over-validation could reject legitimate tokens.

[Answer]: A

---

## Q5: Database error handling in record_decision
If the UPDATE in `record_decision()` fails with a database error (locked, constraint violation, etc.), should the function catch it or let it propagate?

**A)** Let database errors propagate to the caller (recommended)  
**B)** Catch all errors and return False  
**C)** Catch only specific errors like sqlite3.OperationalError  
**D)** Other (please describe)

**Why I recommend A:** The docstring says nothing about error handling, and `approvals.py` wraps the call in a transaction with try/except. Database errors should propagate so the caller can handle them appropriately.

[Answer]: A

---

## Q6: Signature comparison in check_token
The rule says use `hmac.compare_digest` to compare signatures. Should I also validate that both signatures are the same length before comparing?

**A)** No, `hmac.compare_digest` handles different lengths safely (recommended)  
**B)** Yes, check both are 64 characters first, then compare  
**C)** Yes, and pad the shorter one to 64 characters before comparing  
**D)** Other (please describe)

**Why I recommend A:** `hmac.compare_digest` is designed to safely compare values of any length without timing leaks. We already validate the extracted signature is 64 hex chars before computing the expected signature.

[Answer]: A

---

## Assumptions I'm making

Based on reading the given files, I'm proceeding with these assumptions:

1. **The secret key is always 32 bytes:** `approvals.py` creates it with `secrets.token_bytes(32)`, and the test uses `KEY = b"k" * 32`.

2. **Token parts are joined and split with dots:** The docstring says "claim_id.decision.expires_at.signature" and the pattern in `approvals.py` confirms this.

3. **The signature is computed over the UTF-8 encoding of the first three parts:** The `sign()` docstring says "payload (as UTF-8)".

4. **The decision must be exactly "approve" or "reject":** The pattern in `approvals.py` and the DECISIONS dict confirm these exact strings.

5. **Expiry comparison uses `>=` for "expired":** The test has `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, showing that `now == expires_at` counts as expired.

6. **record_decision() updates exactly one row:** The WHERE clause matches claim_id (primary key) and status, so it touches at most one row.

7. **The new_status values are "approved" or "rejected":** From `DECISIONS = {"approve": "approved", "reject": "rejected"}` in `approvals.py`.

Please confirm these assumptions or let me know if anything needs adjustment.
