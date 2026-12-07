# Module 5: Requirements Verification Questions

## Questions

### 1. Token format validation order
When checking a token, should we validate the format (claim ID pattern, decision values, digit counts, hex length) before or after verifying the signature?

**A.** Validate format first, then check signature only if format is valid (saves computation on obviously bad tokens)  
**B.** Check signature first, then validate format (signature check might be faster)  
**C.** Check both independently and return invalid if either fails  
**D.** Other (please describe)

**Recommended:** A — validating format first avoids expensive HMAC computation on malformed input, and an attacker who doesn't know the key will send malformed tokens anyway.

[Answer]: A

---

### 2. Claim ID pattern strictness
The docstring says claim IDs "look like EXP-0035". Should check_token() enforce the exact pattern `EXP-` followed by digits?

**A.** Yes, enforce the exact pattern `EXP-\d+` (matches the test examples)  
**B.** Accept any non-empty string without dots (more flexible for future claim ID formats)  
**C.** Accept anything as the claim ID (no format validation)  
**D.** Other (please describe)

**Recommended:** A — the tests use EXP-0035 and the docstring specifically mentions this form, so enforcing it matches the specification.

[Answer]: A

---

### 3. Expiry timestamp bounds
Should we validate that the expiry timestamp is a reasonable value (not negative, not absurdly far in the future)?

**A.** Yes, reject timestamps before year 2000 or after year 2100  
**B.** Yes, reject negative timestamps only  
**C.** No, accept any integer that fits in the \d{1,12} pattern  
**D.** Other (please describe)

**Recommended:** C — the signature already proves the token came from us, and the expiry check will handle whether it's usable. Adding extra bounds doesn't improve security and might reject valid edge cases.

[Answer]: C

---

### 4. Database transaction handling in record_decision()
The docstring says "don't commit". Should record_decision() start its own transaction, or assume it's called within one?

**A.** Assume the caller started the transaction (the function just executes the UPDATE)  
**B.** Start a new transaction inside the function but don't commit it  
**C.** Use a savepoint for safety  
**D.** Other (please describe)

**Recommended:** A — the docstring says "approvals.py runs this inside its own transaction", and I can see in approvals.py that decide() explicitly manages BEGIN/COMMIT/ROLLBACK, so record_decision() should just execute the UPDATE.

[Answer]: A

---

### 5. Error handling in record_decision()
If the UPDATE query itself fails (database locked, constraint violation, etc.), should record_decision() catch the exception?

**A.** No, let exceptions propagate to the caller (approvals.py)  
**B.** Yes, catch and return False on any database error  
**C.** Yes, catch and log the error, then re-raise  
**D.** Other (please describe)

**Recommended:** A — the caller (approvals.py) has the full transaction context and is better positioned to handle errors. The decide() function in approvals.py already has exception handling in its try/except block.

[Answer]: A

---

### 6. Return value meaning in record_decision()
The function returns True if "this click was first". Should it return False for a claim that doesn't exist at all, or only when the claim exists but is not in manager_review status?

**A.** Return False for both cases (claim doesn't exist, or exists but already decided)  
**B.** Raise an exception if the claim doesn't exist  
**C.** Return None if the claim doesn't exist, False if already decided  
**D.** Other (please describe)

**Recommended:** A — the WHERE clause checks both claim_id and status, so a non-existent claim and an already-decided claim both result in zero rows updated. The function should return False in both cases because "this click was not first" is true for both.

[Answer]: A

---

## Assumptions

Based on the given files and tests, I'm making these assumptions:

1. **Token format is fixed:** The token format `claim_id.decision.expires_at.signature` with exactly three dots is non-negotiable. The tests verify this exact structure.

2. **Only two decisions exist:** "approve" and "reject" are the only valid values. The tests check these explicitly and approvals.py has a DECISIONS dict mapping them to statuses.

3. **Signature is always lowercase hex:** The sign() function returns lowercase hex, and tokens with uppercase hex should be invalid. The tests verify lowercase.

4. **Expiry is inclusive:** A token is expired when `now >= expires_at` (not `now > expires_at`). The test `test_an_expired_link_is_refused()` checks that a token with `expires_at = NOW` is expired when checked at NOW.

5. **Empty or missing token parts mean invalid:** A token with empty strings in any position (like `EXP-0035..1234567890.abc...`) is invalid, not just malformed structure.

6. **The database schema is fixed:** The claims table has columns claim_id (primary key), status, and decided_by, and status = 'manager_review' means waiting. This is confirmed by the test's database() function.

Please fill in [Answer]: for each question above, or let me know if you'd like me to proceed with the recommended options.

