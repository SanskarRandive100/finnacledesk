# Module 5: Code Generation Plan

## Step 1: Import required modules
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`

## Step 2: Implement sign()
- [x] Convert the payload string to UTF-8 bytes using `.encode('utf-8')`
- [x] Create an HMAC object using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hexadecimal digest using `.hexdigest()`

## Step 3: Implement make_token()
- [x] Build the payload string as `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `f"{payload}.{signature}"`

## Step 4: Implement check_token() - format validation
- [x] Split the token by `.` and verify it has exactly 4 parts
- [x] Extract claim_id, decision, expiry_str, and signature from the parts
- [x] Validate claim_id matches pattern `EXP-` followed by digits using a simple check
- [x] Validate decision is either "approve" or "reject"
- [x] Validate expiry_str contains only digits and can be parsed as int
- [x] Validate signature is exactly 64 characters and all are hexadecimal (0-9a-f)
- [x] If any validation fails, return `("invalid", "", "")`

## Step 5: Implement check_token() - signature verification
- [x] Build the expected payload: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute the expected signature using `sign(payload, key)`
- [x] Compare using `hmac.compare_digest(signature, expected_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`

## Step 6: Implement check_token() - expiry check
- [x] Parse expiry as integer: `expires_at = int(expiry_str)`
- [x] Check if `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

## Step 7: Implement record_decision()
- [x] Execute the UPDATE with parameterized query: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters `(new_status, claim_id)`
- [x] Get the row count from the cursor: `cursor.rowcount`
- [x] Return `True` if rowcount is 1, `False` otherwise
- [x] Do NOT call `conn.commit()`

## Step 8: Run module tests
- [x] Run `uv run pytest tests/test_module5.py -v`
- [x] Verify all tests pass

## Step 9: Run all tests
- [x] Run `uv run pytest -v`
- [x] Verify all tests including earlier modules pass

## Step 10: Run terminal commands
- [x] Run `uv run approvals.py list` to see a waiting claim with links
- [x] Copy one of the approve links from the output
- [x] Run `uv run approvals.py decide "<link>"` to verify first decision records
- [x] Run the same decide command again to verify it says already recorded

## Step 11: Run quality checks
- [x] Run `uv run check.py`
- [x] Verify all checks pass
