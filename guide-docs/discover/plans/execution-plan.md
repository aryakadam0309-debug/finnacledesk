# Module 5: Execution Plan

## Files to change

### 1. `links.py` — fill in the four functions

**Changes:**
- `sign()`: import `hmac` and `hashlib`, compute HMAC-SHA256 and return as 64 lowercase hex characters
- `make_token()`: join the first three parts with dots, call `sign()` on that payload, append the signature
- `check_token()`: split on dots, validate each part's format (claim ID pattern, decision in {approve, reject}, expiry digits, signature 64 hex), compute expected signature, compare with `hmac.compare_digest()`, check expiry against `now`
- `record_decision()`: execute one UPDATE with WHERE clause `claim_id = ? AND status = 'manager_review'`, return `cursor.rowcount == 1`

**Order:** `sign()` first (simplest, no dependencies), then `make_token()` (uses `sign()`), then `check_token()` (uses `sign()` and validates), then `record_decision()` (database logic, independent of the others).

---

## Tests to run

1. **Unit tests:** `uv run pytest tests/test_module5.py` — the locked tests for the four functions
2. **All tests:** `uv run pytest` — ensure no regression in earlier modules
3. **Integration test:** `uv run approvals.py list` — verify a waiting claim shows Approve and Reject links
4. **Decision test:** `uv run approvals.py decide "<approve link>"` — verify it prints "Decision recorded: approved", and running again prints "Decision already recorded"
5. **Code quality:** `uv run check.py` — verify style and type hints

---

## What we will not do

- We will not change any other files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py` are given and locked)
- We will not add new endpoints or database tables (the infrastructure exists)
- We will not change the token format or add extra validation beyond the specification
- We will not add logging or print statements in the four functions (the key must stay secret)

