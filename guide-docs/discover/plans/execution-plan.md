# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Changes:**
- Add a Pydantic model `GetMyExpenseClaimsInput` with no fields (empty class body or just `pass`)
- Add `@mcp.tool()` function `get_my_expense_claims` that:
  - Takes `ctx: Context` as its only parameter (no user-provided inputs)
  - Reads `asker_id` from `ctx.request_context.meta` using `getattr()`
  - Raises `ValueError` if asker_id is None
  - Reads `data/expense_claims.csv` using `csv.DictReader`
  - Filters claims where `employee_id` matches the asker
  - Converts `amount` field to integer
  - Sorts by `submitted_on` descending (newest first)
  - Returns the list as JSON string using `json.dumps()`
  - Logs the call to stderr with `logger.info()`

**Imports needed:** Add `csv` and `Path` from `pathlib` (if not already imported)

## Tests to Run

### Module tests
1. `uv run pytest tests/test_module3a.py` - All 7 tests must pass
2. `uv run tools_check.py --as E017` - Should list only EXP-0033
3. `uv run tools_check.py --as E012` - Should list EXP-0031 and EXP-0027 in that order

### Existing validation
4. `uv run check.py` - All lines must pass (no existing functionality broken)

## What We Will Not Do

- **No changes to `mcp_runtime.py`:** It already passes `asker_id` in the meta correctly.
- **No changes to `tests/test_module3a.py`:** These tests are locked.
- **No changes to data files:** The CSV files are given and work as-is.
- **No changes to `handler.py` or the agent:** Part 3b will add the agent that decides when to call this tool. For now the tool exists but the chat page doesn't use it yet.
- **No validation of employee existence:** If the asker doesn't match any claims, we simply return an empty list.
- **No date parsing:** Dates stay as strings in YYYY-MM-DD format from the CSV.
- **No async:** The tool runs synchronously like `search_handbook` does.

## Work Units

This is one unit of work:
1. Add the Pydantic input model and tool function to `server.py`
2. Run all four test commands and verify success

Estimated scope: approximately 30 lines of code in one function, following the pattern of the existing `search_handbook` tool.
