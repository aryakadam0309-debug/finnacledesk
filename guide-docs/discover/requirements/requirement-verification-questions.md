# Requirements Verification Questions: Module 4

## Question 1: Check result structure for all three rules
The docstring says the function returns checks for all three rules. Should `decide_claim()` always return all three check entries (FIN-001, FIN-003, FIN-008) even when an earlier rule fails, or should it stop after the first failure?

A. Always return all three check entries, even if one fails early  
B. Stop and return only checks up to the first failure  
C. Return checks only for rules that were actually evaluated  
D. Other (please describe)

**Recommendation:** A - The tests show all three checks in the result regardless of which one fails (see `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` which accesses `checks[0]` even though it fails). Returning all checks gives the manager complete information about why a claim needs review.

[Answer]:D "Yes, record all three checks. If a claim is both a duplicate and late, refuse it under FIN-008."

---

## Question 2: Vendor normalization details
The duplicate rule compares vendors "ignoring capitals and extra spaces". What exactly should normalization do?

A. Convert to lowercase, collapse multiple spaces to one, strip leading/trailing spaces  
B. Convert to lowercase, remove all spaces completely  
C. Convert to lowercase only, keep spaces as-is  
D. Other (please describe)

**Recommendation:** A - The test shows "CAFE AROMA" matching "Cafe  Aroma " (note the double space in the middle and trailing space). This means we need lowercase conversion, internal space collapsing, and trim. This is the most practical approach for catching duplicates while handling data entry variations.

[Answer]:D"Change both names to capitals and remove extra spaces before comparing them. Build a set of (vendor, date) pairs once from the earlier claims, and look each new claim up in it."

---

## Question 3: Date comparison for the deadline rule
The rule says "30 days passes, 31 fails" using `today` as the reference. How should we calculate the age?

A. `(today - expense_date).days <= 30` passes (expense on Nov 9, today Dec 9 = 30 days old, passes)  
B. `(today - expense_date).days < 30` passes (only 29 days or less passes)  
C. Check that expense_date is on or after `today - timedelta(days=30)`  
D. Other (please describe)

**Recommendation:** A - The test `test_thirty_days_old_passes` uses expense_date "2026-11-09" with TODAY "2026-12-09", which is exactly 30 days. The test `test_thirty_one_days_old_is_refused_by_fin_003` uses "2026-11-08" (31 days) and expects refusal. So 30 days passes, 31 fails means `age <= 30`.

[Answer]:A

---

## Question 4: Multiple rules failing - which decided_by wins?
If both FIN-003 (deadline) and FIN-008 (duplicate) fail, which rule should be in `decided_by`?

A. The first rule that failed  
B. FIN-008 (duplicate) takes priority over FIN-003 (deadline)  
C. FIN-003 (deadline) takes priority over FIN-008 (duplicate)  
D. Other (please describe)

**Recommendation:** B - The test `test_a_duplicate_wins_over_the_deadline` shows a claim that is both a duplicate and past the deadline (expense_date "2026-11-01" is 38 days old), and the test expects `decided_by` to be "FIN-008". This makes sense: a duplicate is more serious than a late claim, since the company may have already paid once.

[Answer]:B

---

## Question 5: Empty or missing grade handling
If the grade is an empty string or not in the meal_limit dictionary, should the function:

A. Send to manager_review because we can't verify the limit  
B. Refuse the claim  
C. Approve if other rules pass  
D. Other (please describe)

**Recommendation:** A - The test `test_no_known_limit_for_the_grade_goes_to_the_manager` passes an empty grade and expects manager_review. The docstring says "anything not clearly fine goes to a person, never to approval" and explicitly mentions "no limit known for the grade" as an example. So we can't approve without a known limit.

[Answer]:A

---

## Question 6: Check "checked" field format
Each check needs a "checked" field showing what was compared. What level of detail is expected?

A. Simple statement like "Amount ₹2600 against limit ₹2500"  
B. Technical format with the actual values used in comparison  
C. Human-readable explanation suitable for showing to the employee  
D. Other (please describe)

**Recommendation:** C - The test `test_each_check_says_what_was_compared` only verifies that `check["checked"]` exists and is truthy. Looking at `claim_decision.py` for consistency, checks use natural language like "category read from the receipt: meal". Keep it simple, human-readable, and factual - this will be shown to employees and managers.

[Answer]:C

---

## Assumptions

Based on the code, tests, and docstring, I'm making these assumptions:

1. **Date format:** The `expense_date` in the claim dict is a string in "YYYY-MM-DD" format that needs to be parsed to `datetime.date` for comparison.

2. **Amount type:** The claim's amount is already a number (int or float), not a string requiring parsing.

3. **Earlier claims format:** Each entry in `earlier_claims` has "vendor" (string) and "expense_date" (string in "YYYY-MM-DD" format).

4. **Check ordering:** The checks list should contain entries in the order FIN-001, FIN-003, FIN-008 (as shown in `test_a_claim_that_passes_all_three_rules_is_approved`).

5. **Decision priority:** The logic should evaluate in order but return the right decision: refuse for FIN-008 or FIN-003, manager_review for FIN-001 failures or unknown grades, approved only if all pass.

6. **Performance:** The duplicate check using a set is about efficiency - with many earlier claims, checking membership in a set is O(1) versus O(n) for a list scan.

Are these assumptions correct?

[Answer]:
