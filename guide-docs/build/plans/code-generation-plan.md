# Code Generation Plan - Module 3a

## Steps

### Step 1: Add imports to server.py
- [x] Add `csv` import at the top
- [x] Add `from pathlib import Path` at the top

**Why:** We need `csv.DictReader` to parse the CSV file, and `Path` to navigate from the server.py location to the data folder.

### Step 2: Create the empty Pydantic input model
- [x] Add class `GetMyExpenseClaimsInput(BaseModel)` with `pass` as the body

**Why:** This model validates the tool's input (which is empty). The test `test_the_tool_takes_no_inputs()` checks that the tool's schema has no properties, which means the input model must accept no fields.

### Step 3: Write the tool function signature and docstring
- [x] Add `@mcp.tool()` decorator
- [x] Define `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Write the docstring describing what the tool returns, the eight fields and their formats, and that it takes no input

**Why:** The docstring becomes the tool's description that the AI model sees. It must explain the data format (dates as YYYY-MM-DD, amounts in rupees) so the model knows how to interpret the results. No input parameter except `ctx` means the model has no way to request another employee's data.

### Step 4: Read and validate the asker
- [x] Get asker_id with `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Add log line: `logger.info("get_my_expense_claims called by %s", asker_id)`
- [x] Check if asker_id is None and raise `ValueError("No asker_id provided")` if so

**Why:** The asker comes from the request meta (set by the desk), never from the model. If there's no asker, the tool must fail with an error that says so. The test `test_a_call_with_no_asker_is_refused()` checks this.

### Step 5: Build the path to the CSV file
- [x] Calculate `csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`

**Why:** We navigate from the server.py file location to find the project root, then into the data folder. This works even if the working directory changes.

### Step 6: Read and filter the claims
- [x] Open the CSV file and create a `csv.DictReader`
- [x] Filter rows where `row["employee_id"] == asker_id`
- [x] Convert each row's `amount` field to an integer
- [x] Collect the filtered claims into a list

**Why:** We only return claims that match the asker's employee ID. The amount is a string in the CSV but should be an integer in the JSON output for cleaner data. The test `test_an_employee_sees_only_their_own_claims()` verifies that E017 sees only their claim, not anyone else's.

### Step 7: Sort the claims by submission date
- [x] Sort the list by `submitted_on` descending (newest first)

**Why:** The requirement says "newest first" and the test `test_claims_come_newest_first()` expects EXP-0031 before EXP-0027 based on submission date.

### Step 8: Return the result as JSON
- [x] Use `json.dumps(claims, ensure_ascii=False)` and return the string

**Why:** The tool returns a JSON string. `ensure_ascii=False` preserves any Unicode characters in vendor names.

### Step 9: Run the module tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all 7 tests pass
- [x] Run `uv run tools_check.py --as E017` and verify only EXP-0033 appears
- [x] Run `uv run tools_check.py --as E012` and verify EXP-0031 and EXP-0027 appear in that order

**Why:** These verify the tool works correctly: returns only the asker's claims, sorted newest first, with the right fields.

### Step 10: Run the existing validation
- [x] Run `uv run check.py` and verify every line passes

**Why:** This confirms we haven't broken any existing functionality.
