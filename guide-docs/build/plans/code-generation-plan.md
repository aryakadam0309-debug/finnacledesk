# Code Generation Plan: Module 4 - Claim Decision in Code

## File: `claim_rules.py`

### Step 1: Create helper function to normalize vendor names
- [x] Add `_normalize_vendor(vendor: str) -> str` helper function above `decide_claim()`
- [x] Convert vendor to uppercase
- [x] Use `" ".join(vendor.split())` to collapse multiple spaces and strip leading/trailing spaces
- [x] Return normalized string

### Step 2: Parse the expense date from string to date object
- [x] Import `datetime` at the top if needed (already imported)
- [x] Parse `claim["expense_date"]` from "YYYY-MM-DD" string to `datetime.date` using `date.fromisoformat()`
- [x] Store as `expense_date` variable

### Step 3: Build the duplicate detection set
- [x] Create empty set `earlier_set`
- [x] Loop through `earlier_claims` list
- [x] For each earlier claim, normalize the vendor and parse the date
- [x] Add `(normalized_vendor, date)` tuple to the set
- [x] This happens once at the start, making each duplicate check O(1)

### Step 4: Check FIN-001 meal limit
- [x] Get the employee's grade from `claim["grade"]`
- [x] Look up the grade in `rules["meal_limit"]` dictionary
- [x] If grade not found or empty, mark check as failed (unknown limit)
- [x] If found, compare `claim["amount"]` <= limit
- [x] Create check dict: `{"rule_id": "FIN-001", "name": "Meal expense within limit", "checked": "<amount> against limit for grade <grade>: <limit>", "passed": <bool>}`
- [x] Store pass/fail result for later decision logic

### Step 5: Check FIN-003 deadline
- [x] Calculate age in days: `(today - expense_date).days`
- [x] Compare age <= `rules["max_age_days"]` (30)
- [x] Create check dict: `{"rule_id": "FIN-003", "name": "Submitted within deadline", "checked": "Expense dated <date>, <age> days old (deadline: <max_age> days)", "passed": <bool>}`
- [x] Store pass/fail result

### Step 6: Check FIN-008 duplicate
- [x] Normalize the claim's vendor
- [x] Create tuple `(normalized_vendor, expense_date)`
- [x] Check if tuple exists in `earlier_set`
- [x] Create check dict: `{"rule_id": "FIN-008", "name": "Not a duplicate", "checked": "Vendor '<vendor>' on <date>: <'duplicate found' or 'no duplicate'>", "passed": <bool>}`
- [x] Store pass/fail result

### Step 7: Determine the decision and decided_by
- [x] If FIN-008 failed (duplicate): decision = "refused", decided_by = "FIN-008"
- [x] Else if FIN-003 failed (deadline): decision = "refused", decided_by = "FIN-003"
- [x] Else if FIN-001 failed (over limit or unknown grade): decision = "manager_review", decided_by = ""
- [x] Else all three passed: decision = "approved", decided_by = "AUTO-001"
- [x] This order implements the priority: duplicates > deadline > meal limit

### Step 8: Return the result dictionary
- [x] Build result dict with three keys: "decision", "decided_by", "checks"
- [x] "checks" is a list containing the three check dicts in order: FIN-001, FIN-003, FIN-008
- [x] Return the result

## Verification After Implementation
- [ ] Run `uv run pytest tests/test_module4.py` - all tests pass
- [ ] Run `uv run pytest` - all tests including earlier modules pass
- [ ] Run integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` - shows "Approved automatically (AUTO-001)"
- [ ] Run `uv run check.py` - all checks pass
