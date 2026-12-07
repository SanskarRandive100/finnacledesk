# Module 5: Execution Plan

## Files to change

### 1. `links.py` (modify)
Fill in the four empty functions:
- `sign()`: import hmac and hashlib, compute HMAC-SHA256, return as hex
- `make_token()`: build the payload from the three parts, call sign(), return the full token
- `check_token()`: parse and validate the token format, verify the signature with compare_digest, check expiry
- `record_decision()`: execute the guarded UPDATE and return whether a row was changed

## Tests to run

### Module 5 tests
Run `uv run pytest tests/test_module5.py` to verify all four functions work correctly with the locked test suite.

### All existing tests
Run `uv run pytest` to confirm earlier modules still pass.

### Terminal command tests
1. `uv run approvals.py list` to see a waiting claim with links (file RC-10 as E013 if needed)
2. `uv run approvals.py decide "<approve link>"` to verify "Decision recorded: approved"
3. Run the same decide command again to verify "Decision already recorded"

### Code quality
Run `uv run check.py` to verify all quality checks pass.

### Manual verification
Test the approval flow through the web interface at `http://127.0.0.1:8000/manager` to see the pages render correctly (not a success criterion, but good to verify the integration works).

## What will NOT be done
- No changes to `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (given files)
- No creation of key management code (already in `approvals.py`)
- No database schema changes (the claims table already exists)
- No web page styling or layout changes (already complete)
- No additional test files (the locked tests cover everything needed; extra tests are optional)
- No changes to transaction management (`approvals.py` handles this)
