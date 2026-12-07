# Module 5: Requirements

## Goal
Implement four functions in `links.py` that enable secure manager approval links with cryptographic signatures and "first click wins" logic, so a manager can approve or reject expense claims through tamper-proof links where only the first decision is recorded.

## Functional Requirements

### FR1: Cryptographic signature generation
`sign(payload, key)` computes an HMAC-SHA256 signature of the payload string using the provided key, returning it as 64 lowercase hexadecimal characters.

**How it will be tested:** Call `sign("EXP-0035.approve.1800172800", KEY)` and verify the output matches the expected hash. Verify different payloads produce different signatures, and the same payload with different keys produces different signatures.

### FR2: Token creation
`make_token(claim_id, decision, expires_at, key)` creates a signed token in the form `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 of the first three parts joined by dots.

**How it will be tested:** Create a token and verify it has four dot-separated parts, starts with the claim_id and decision, and passes validation in `check_token()`.

### FR3: Token validation
`check_token(token, key, now)` validates a token's format, signature, and expiry. It returns a tuple `(outcome, claim_id, decision)` where outcome is:
- "invalid" if the token has wrong format (not four dot-separated parts; claim ID not matching pattern EXP-\d+; decision not "approve" or "reject"; expiry not digits; signature not 64 hex characters) or if the signature doesn't match
- "expired" if `now >= expires_at`
- "ok" if the token is valid and not expired

For "invalid" tokens, return empty strings for claim_id and decision. Signatures must be compared with `hmac.compare_digest()` to prevent timing attacks.

**How it will be tested:** Validate a good token returns "ok" with correct claim_id and decision. Verify that changing any character in any part returns "invalid". Verify a token at or past its expiry returns "expired". Verify badly formatted tokens return "invalid".

### FR4: First-click-wins decision recording
`record_decision(conn, claim_id, new_status)` records the manager's decision by updating the claim's status, but only if it's still waiting for review. It returns True if this was the first decision (the update changed a row), False if someone already decided.

The function uses a single guarded UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The row count tells whether this click was first. The function does not commit; the caller manages the transaction.

**How it will be tested:** Call it once and verify it returns True and updates the status. Call it again and verify it returns False and doesn't change the status. Verify claims not in "manager_review" status are never changed.

## Guardrails

### G1: Timing attack prevention
Signature comparison must use `hmac.compare_digest()`, never `==` or `!=`. Direct comparison can reveal information about the correct signature through timing differences, allowing an attacker to forge signatures character by character.

**How code enforces it:** `check_token()` uses `hmac.compare_digest()` to compare the extracted signature with the computed signature.

### G2: Race condition prevention
The decision recording must be atomic: only the first of simultaneous clicks wins. Reading the status and then writing it separately would allow both clicks to pass the read check.

**How code enforces it:** `record_decision()` uses one UPDATE with `WHERE status = 'manager_review'`, which is atomic at the database level. The row count definitively says whether this click was first.

### G3: No signature tampering
Any change to a token's claim_id, decision, or expiry must invalidate its signature. The signature covers all three parts in order.

**How code enforces it:** The signature is computed over the string "claim_id.decision.expires_at" (the first three parts joined with dots), so changing any part breaks the signature check.

### G4: Transaction ownership
`record_decision()` must not commit, because `approvals.py` manages the transaction and needs to also update the approval_requests table. Committing inside the function would prevent the caller from rolling back both changes together.

**How code enforces it:** `record_decision()` runs only the UPDATE statement, with no COMMIT or `conn.commit()` call.

## Out of Scope
- Creating or managing the secret key (handled by `approvals.py`)
- Storing link expiry times (handled by `approvals.py`)
- Web page rendering (handled by `approval_pages.py`)
- Transaction management (handled by `approvals.py`)
- Input sanitization for SQL injection (using parameterized queries, standard practice)
