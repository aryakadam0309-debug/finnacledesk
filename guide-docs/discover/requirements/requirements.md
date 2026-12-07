# Module 5: Requirements

## Goal

Fill in four functions in `links.py` to create signed approval links that cannot be forged and to enforce "first click wins" when the manager decides a claim.

## Functional Requirements

### FR1: Generate HMAC-SHA256 signatures
`sign(payload, key)` returns the HMAC-SHA256 signature of the payload string (UTF-8 encoded) using the given key, as 64 lowercase hexadecimal characters.

**Test:** Call `sign("EXP-0035.approve.1800172800", KEY)` and verify it returns the expected 64-character hex string. Change one byte in the payload or key and verify the signature changes.

---

### FR2: Create signed tokens
`make_token(claim_id, decision, expires_at, key)` assembles a token in the form `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 (from `sign()`) over the first three parts joined by dots.

**Test:** Call `make_token("EXP-0035", "approve", LATER, KEY)` and verify the result starts with `"EXP-0035.approve."`, has exactly three dots, and passes `check_token()`.

---

### FR3: Validate token format and signature
`check_token(token, key, now)` returns `(outcome, claim_id, decision)` where outcome is:
- `"invalid"` if the token format is wrong (not four dot-separated parts; claim ID not matching `EXP-\d+`; decision not "approve" or "reject"; expiry not 1-12 digits; signature not exactly 64 hex characters; or signature doesn't match). Return `("invalid", "", "")`.
- `"expired"` if the token is well-formed and validly signed but `now >= expires_at`. Return `("expired", claim_id, decision)`.
- `"ok"` if the token is well-formed, validly signed, and not expired. Return `("ok", claim_id, decision)`.

**Test:** A good token returns `("ok", ...)`. Changing any character in any part makes it invalid. A token signed with a different key is invalid. A token with `now >= expires_at` is expired. Malformed tokens (too few parts, wrong decision value, non-digits in expiry, wrong signature length) are invalid.

---

### FR4: Record the decision exactly once
`record_decision(conn, claim_id, new_status)` updates the claim's status to `new_status` and sets `decided_by` to `"manager"`, but only if the claim's status is still `"manager_review"`. It returns `True` if this call was the first (the UPDATE changed a row), or `False` if the claim was already decided or doesn't exist (the UPDATE changed nothing).

**Test:** Insert a claim with status `"manager_review"`. Call `record_decision(conn, "EXP-0035", "approved")` and verify it returns `True` and the status is now `"approved"`. Call it again (or with `"rejected"`) and verify it returns `False` and the status is still `"approved"`. Verify that a claim with any other status is never changed.

---

## Guardrails

### G1: Signatures use constant-time comparison
Signatures are compared with `hmac.compare_digest()`, never with `==`, so the comparison time doesn't leak information about how much of a forged signature was correct. This prevents timing attacks.

**Enforcement:** `check_token()` uses `hmac.compare_digest(computed_signature, provided_signature)` to compare the HMAC values.

**Test:** Code review confirms `hmac.compare_digest` is used, not `==` or `!=`.

---

### G2: "First click wins" is atomic
The manager's decision is recorded with one guarded UPDATE query whose WHERE clause includes both `claim_id = ?` and `status = 'manager_review'`. The row count tells whether this click was first. No separate read-then-write, so two simultaneous clicks cannot both succeed.

**Enforcement:** `record_decision()` executes `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` and returns `cursor.rowcount == 1`.

**Test:** The locked test `test_a_second_click_changes_nothing()` verifies that calling `record_decision()` twice results in only the first decision being recorded.

---

### G3: No commit in record_decision()
`record_decision()` does not commit the transaction. The caller (`approvals.py`) manages the transaction boundaries, calling BEGIN before and COMMIT or ROLLBACK after.

**Enforcement:** `record_decision()` contains no `conn.commit()` call.

**Test:** Code review confirms no commit. The integration test with `approvals.py decide` verifies the transaction is committed by the caller.

---

### G4: The secret key never appears in logs or output
The key is passed as a parameter, used for HMAC, and never printed, logged, or returned in error messages.

**Enforcement:** None of the four functions print or log the key parameter.

**Test:** Code review confirms no print/log statements that include the key. The key check at Finish confirms no key appears in staged files.

---

## Testing Strategy

- **Unit tests (locked):** `tests/test_module5.py` tests each function in isolation with known inputs and verifies exact outputs. These tests are locked and must pass as-is.

- **Integration test (terminal):** `uv run approvals.py list` and `uv run approvals.py decide "<link>"` exercise the full flow: creating a token, checking it, and recording the decision through the database.

- **Regression:** `uv run pytest` runs all earlier modules' tests to ensure no existing behavior is broken.

- **Code quality:** `uv run check.py` verifies style, type hints, and other project standards.

