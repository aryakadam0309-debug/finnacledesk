# Requirements: Module 4 - Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or needs manager review. The function applies three business rules in pure Python - no AI calls, no file access, no database queries - making the decision logic testable and immune to prompt injection attacks.

## Functional Requirements

### FR1: Apply FIN-001 meal limit by employee grade
The function checks the claim amount against the employee's grade-specific meal limit from the rules dictionary. Claims at or under the limit pass this check; claims over the limit or with unknown grades fail and require manager review.

**Test:** A grade-3 employee claiming ₹2500 passes; ₹2501 fails. A grade-1 employee claiming ₹1800 fails (over their ₹1500 limit). An employee with no known grade (empty string or not in the limits table) requires manager review.

### FR2: Apply FIN-003 deadline (30 days)
The function checks that the expense date is at most 30 days old compared to today's date. Ages are calculated as `(today - expense_date).days`. An expense 30 days old passes; 31 days old is refused.

**Test:** With today as 2026-12-09, an expense dated 2026-11-09 (30 days) passes. An expense dated 2026-11-08 (31 days) is refused with `decided_by` set to "FIN-003".

### FR3: Apply FIN-008 duplicate detection
The function checks whether an earlier claim from the same employee has the same vendor and expense date. Vendor names are normalized to uppercase with extra spaces removed before comparison (e.g., "Cafe  Aroma " becomes "CAFE AROMA"). Duplicates are refused.

**Test:** If the employee previously filed a claim for "CAFE AROMA" on 2026-12-07, a new claim for "Cafe  Aroma " on the same date is refused with `decided_by` set to "FIN-008". The same vendor on a different date is not a duplicate.

### FR4: Return all three checks with decision
The function always returns all three checks (FIN-001, FIN-003, FIN-008) in that order, each with rule_id, name, what was checked, and pass/fail status. The decision is "approved" only if all three pass, "refused" if FIN-008 or FIN-003 fail, and "manager_review" if FIN-001 fails or the grade is unknown.

**Test:** Every result contains three check entries. A claim that passes all checks returns `{"decision": "approved", "decided_by": "AUTO-001", "checks": [three entries all passed]}`.

### FR5: Prioritize duplicate refusals
When both FIN-003 (deadline) and FIN-008 (duplicate) fail, the function refuses under FIN-008 because a duplicate is more serious than a late claim.

**Test:** A claim that is both a duplicate and 38 days old returns `decided_by` as "FIN-008", not "FIN-003".

## Guardrails

**G1: Pure function with no side effects**  
`decide_claim()` receives all data as arguments (the claim, rules, earlier claims, today's date) and returns a decision dictionary. It makes no AI calls, reads no files, queries no database, and accesses no system clock. This isolation makes the function easy to test and immune to external manipulation.  
**How code enforces it:** The function signature accepts all inputs as parameters. Tests pass without environment setup, database, or API keys.

**G2: Safe-by-default decisions**  
Any claim that is not clearly approvable goes to manager review, never to automatic approval. This includes claims over the limit, claims with unknown employee grades, or any unexpected data.  
**How code enforces it:** The function returns "manager_review" for FIN-001 failures and unknown grades. Only claims passing all three rules return "approved".

**G3: Efficient duplicate detection**  
The function builds a set of normalized (vendor, date) pairs once from the earlier claims list, then checks each claim with a single O(1) lookup. This keeps the function fast even with hundreds of earlier claims.  
**How code enforces it:** The duplicate check uses `(normalized_vendor, date) in earlier_set` where the set is built once at the start of the function.

## How Requirements Will Be Tested

1. **Unit tests in `tests/test_module4.py`** verify each rule individually (at limit, over limit, different grades), the 30-day boundary (passes at 30, fails at 31), duplicate detection with normalized vendor names, priority when multiple rules fail, and that all three checks appear in every result.

2. **Integration test with real receipt** runs `uv run ask.py --receipt receipts/RC-14.png --as E012` followed by `uv run ask.py "Yes, file it" --as E012` and verifies the response contains "Approved automatically (AUTO-001)".

3. **Code quality check** runs `uv run check.py` to verify the code follows project style and has no linting errors.

4. **Regression test** runs `uv run pytest` to ensure all earlier modules' tests still pass.
