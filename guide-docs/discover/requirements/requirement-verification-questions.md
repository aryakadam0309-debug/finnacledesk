# Requirements Verification Questions - Module 3a

## Questions

### Question 1: Error handling for missing asker
When the tool is called without an asker_id in the request meta (which should never happen in production, but the test checks it), what error should the tool raise?

**Options:**
- A. `ValueError` with message "No asker_id in request"
- B. `RuntimeError` with message "No asker_id provided"
- C. Any error that includes the word "asker" in the message (to satisfy the test)
- D. `PermissionError` with a security-focused message

**Recommended:** C (most flexible, satisfies test requirement)
The test checks that `result.isError` is True and that "asker" appears in the message. Any exception will make isError true, and we just need "asker" in the text.

[Answer]:

### Question 2: Empty result for unknown employees
When an employee ID is provided but doesn't exist in employees.csv, should the tool:

**Options:**
- A. Return an empty list `[]`
- B. Raise an error "Unknown employee"
- C. Log a warning and return empty list
- D. Return a message explaining no employee found

**Recommended:** A (return empty list)
The test `test_an_unknown_employee_gets_no_claims()` expects `[]`. This is also the natural behavior: if someone has no claims, we return nothing.

[Answer]:

### Question 3: CSV file location
The CSV files are at `data/expense_claims.csv` and `data/employees.csv`. Should the tool:

**Options:**
- A. Use relative path from the server.py file location
- B. Use `Path(__file__).parent.parent / "data" / "expense_claims.csv"` to find the project root
- C. Read from an environment variable for data directory
- D. Hardcode the path as "data/expense_claims.csv" and rely on cwd

**Recommended:** B (navigate from __file__)
The MCP server runs with `cwd=PROJECT_FOLDER` per mcp_runtime.py, so option D would work, but option B is more robust if the working directory ever changes.

[Answer]:

### Question 4: Sorting "newest first"
The task says "newest first". Should this sort by:

**Options:**
- A. `expense_date` (when the expense occurred), descending
- B. `submitted_on` (when the claim was filed), descending
- C. Either one, as long as it's consistent
- D. `claim_id` assuming they are sequential

**Recommended:** B (submitted_on)
"Newest first" in a claims context typically means most recently submitted, not the expense itself. The test `test_claims_come_newest_first()` expects EXP-0031 before EXP-0027, and looking at the data: EXP-0031 submitted 2026-12-02, EXP-0027 submitted 2026-11-21. So "newest" = most recently submitted.

[Answer]:

### Question 5: Validation of employee existence
Should the tool validate that the asker exists in employees.csv before searching claims?

**Options:**
- A. Yes, raise an error if asker not in employees.csv
- B. No, just search claims and return whatever matches (even if empty)
- C. Log a warning but proceed with the search
- D. Other (please describe)

**Recommended:** B (no validation)
The test shows that an unknown employee (E999) simply gets an empty list, not an error. This keeps the tool simple: filter claims by employee_id, return what matches.

[Answer]:

### Question 6: Field types in JSON output
The tool returns JSON. Should numeric amounts be:

**Options:**
- A. Returned as integers (650, 1840, 4200)
- B. Returned as strings ("650", "1840")
- C. Returned as floats with decimals (650.0, 1840.0)
- D. Other (please describe)

**Recommended:** A (integers)
The CSV has whole rupee amounts with no decimal points. The test checks that the data is there but doesn't specify format. Integers are the natural type for whole rupee amounts, cleaner than "650.0" or "650".

[Answer]:

## Assumptions

Based on the given files and tests, I'm assuming:

1. **No validation of employee existence is needed.** The tool simply filters claims where `employee_id` matches the asker, and returns an empty list if none match.

2. **All fields from the CSV go into the JSON output:** claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. The test checks for eight fields.

3. **The CSV files are always present and readable.** If they're missing, the tool should let the error propagate (FileNotFoundError) rather than catching it.

4. **Dates stay as strings in YYYY-MM-DD format** as they appear in the CSV. No parsing to datetime objects is needed.

5. **The tool runs synchronously.** The existing `search_handbook` tool is synchronous (plain `def`, not `async def`), so this one will be too.

6. **The decided_by field can be empty** in pending claims (like EXP-0033). We return it as an empty string, not null or omitted.

Please fill in your answers above, or type "proceed" if the recommended options are all acceptable.
