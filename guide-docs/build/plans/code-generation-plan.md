# Module 5: Code Generation Plan

## Implementation steps

### Setup
- [x] Add imports to `links.py`: `import hmac` and `import hashlib`

### Function 1: sign()
- [x] Encode the payload string to UTF-8 bytes
- [x] Compute HMAC-SHA256 using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Convert the digest to hexadecimal using `.hexdigest()`
- [x] Return the hex string (already lowercase)

### Function 2: make_token()
- [x] Join claim_id, decision, and expires_at with dots: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `f"{payload}.{signature}"`

### Function 3: check_token()
- [x] Split the token on dots; if not exactly 4 parts, return `("invalid", "", "")`
- [x] Extract claim_id, decision, expiry_str, provided_sig from the parts
- [x] Validate claim_id matches pattern `EXP-` followed by digits using regex or manual check
- [x] Validate decision is either "approve" or "reject"
- [x] Validate expiry_str is 1-12 digits (and convert to int)
- [x] Validate provided_sig is exactly 64 hexadecimal characters (all in `0-9a-f`)
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Compute the expected signature by calling `sign(f"{claim_id}.{decision}.{expiry_str}", key)`
- [x] Compare signatures using `hmac.compare_digest(expected_sig, provided_sig)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Check if expired: if `now >= expiry`, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

### Function 4: record_decision()
- [x] Execute UPDATE query: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters `(new_status, claim_id)`
- [x] Get the row count from `cursor.rowcount`
- [x] Return `True` if rowcount is 1, `False` otherwise
- [x] Do NOT call `conn.commit()`

### Testing
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [x] Run `uv run pytest` and verify all tests pass (including earlier modules)
- [x] Run `uv run approvals.py list` and verify a waiting claim shows with links
- [x] Run `uv run approvals.py decide "<approve link>"` and verify it prints "Decision recorded: approved"
- [x] Run the same decide command again and verify it prints "Decision already recorded"
- [x] Run `uv run check.py` and verify all checks pass

