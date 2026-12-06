# Requirements - Module 3a: Expense Claims Tool

## Goal

Add a secure tool to the FinnacleDesk MCP server that lets employees retrieve their own expense claims. The tool enforces the most critical security rule in a finance system: an employee must never see another employee's claims, regardless of how the AI model phrases the request.

## Functional Requirements

### FR1: Return only the asker's claims
The tool `get_my_expense_claims` returns a JSON list of expense claims belonging to the employee who is asking. Each claim includes these eight fields: `claim_id`, `employee_id`, `expense_date` (YYYY-MM-DD), `vendor`, `category`, `amount` (integer rupees), `status`, `decided_by`, and `submitted_on` (YYYY-MM-DD).

**How tested:** `test_an_employee_sees_only_their_own_claims()` calls the tool as E017 and verifies only claim EXP-0033 is returned. `test_claims_come_newest_first()` calls as E012 and checks both claims are E012's.

### FR2: Sort results newest first
Claims are sorted by submission date descending, so the most recently submitted claim appears first in the list.

**How tested:** `test_claims_come_newest_first()` verifies E012's claims come in order EXP-0031, EXP-0027 (submitted 2026-12-02 and 2026-11-21 respectively).

### FR3: Accept no input parameters
The tool has zero inputs. The AI model receives no way to name or select an employee, so it cannot ask for someone else's data.

**How tested:** `test_the_tool_takes_no_inputs()` reads the tool's input schema and confirms the `properties` object is empty.

### FR4: Handle unknown employees gracefully
If the asker's employee ID doesn't match any claims, return an empty list.

**How tested:** `test_an_unknown_employee_gets_no_claims()` calls the tool as E999 and expects `[]`.

## Guardrails

### G1: Asker identity comes from the system, never from the model
The employee ID is read from `ctx.request_context.meta.asker_id`, which the desk's `mcp_runtime.py` injects into every MCP request. The AI model never sees this field and cannot influence it. The tool uses `getattr(ctx.request_context.meta, "asker_id", None)` to read it safely.

**Code enforcement:** The tool's Pydantic input model accepts no fields. The only way to get the employee ID is from the request meta.

**How tested:** `test_the_tool_takes_no_inputs()` confirms the model cannot pass an employee ID.

### G2: Calls without an asker are rejected
If a request arrives without `asker_id` in the meta (a system error, not a normal case), the tool raises an error that includes the word "asker" in the message.

**Code enforcement:** The tool checks if `asker_id` is None and raises a `ValueError` immediately.

**How tested:** `test_a_call_with_no_asker_is_refused()` calls the tool without meta, verifies `result.isError` is True, and checks "asker" appears in the error message.

### G3: No secrets leak through logs
The MCP server communicates over standard output. Any print statement breaks the connection. All logging goes to standard error only.

**Code enforcement:** Use `logger.info()` for diagnostics, never `print()`.

**How tested:** Manual inspection that the tool uses only `logger` for output, and all tests pass (they would fail if stdout were corrupted).

## Success Criteria Summary

1. `uv run pytest tests/test_module3a.py` passes all tests.
2. `uv run tools_check.py --as E017` returns exactly EXP-0033.
3. `uv run tools_check.py --as E012` returns exactly EXP-0031 and EXP-0027, in that order.
4. `uv run check.py` passes every existing validation.
