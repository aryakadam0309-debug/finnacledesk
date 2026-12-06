# Execution Plan: Module 4 - Claim Decision in Code

## Files to Change

### 1. `claim_rules.py` (modify)
Replace the `raise NotImplementedError` stub in `decide_claim()` with the implementation of three business rules:
- FIN-001: Check claim amount against employee grade's meal limit
- FIN-003: Check expense date is within 30 days of today
- FIN-008: Check for duplicate (same vendor and date in earlier claims)

The function will:
1. Build a set of normalized (vendor, date) pairs from earlier_claims for efficient duplicate lookup
2. Check the meal limit (FIN-001): pass if at or under limit, fail if over or grade unknown
3. Check the deadline (FIN-003): pass if 30 days old or less, fail if 31+ days old
4. Check for duplicates (FIN-008): fail if the normalized (vendor, date) pair exists in the set
5. Build three check entries with rule_id, name, checked description, and passed status
6. Return decision ("approved", "refused", or "manager_review"), decided_by, and checks list

## Tests to Run

### 1. Module 4 unit tests
Run `uv run pytest tests/test_module4.py` to verify all twelve test cases pass:
- Meal limit checks: at limit passes, over limit fails, grade-specific limits, unknown grade fails
- Deadline checks: 30 days passes, 31 days fails
- Duplicate checks: same vendor and date fails, same vendor different date passes, vendor normalization
- Priority: duplicate wins over deadline when both fail
- Structure: all three checks present in result, each with checked field

### 2. Full test suite
Run `uv run pytest` to ensure earlier modules' tests still pass (no regressions).

### 3. Integration test with real receipt
Run `uv run ask.py --receipt receipts/RC-14.png --as E012` to submit RC-14, then `uv run ask.py "Yes, file it" --as E012` to confirm it. Verify the response shows "Approved automatically (AUTO-001)".

### 4. Code quality check
Run `uv run check.py` to verify code style, linting, and formatting rules pass.

## What Will Not Be Done

- No changes to the given files: `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`
- No changes to the locked test file: `tests/test_module4.py`
- No new test files (the existing tests are comprehensive)
- No changes to data files: `rule_card.csv`, `employees.csv`
- No database schema changes
- No changes to the chat page UI or receipt reading flow
- No additional business rules beyond the three specified (FIN-001, FIN-003, FIN-008)
