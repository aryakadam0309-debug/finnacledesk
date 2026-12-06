# Module 3b: Requirements

## Goal

Add two functions that protect the desk and control costs: a guard that refuses questions about other employees before any AI call, and an agent that answers with tools but stops after 4 AI calls.

## Functional Requirements

### FR1: Guard refuses other employees' IDs
`guard.refusal_for(text, asker_id)` searches the message for staff IDs (the letter E, case-insensitive, followed by 3 or 4 digits, as a whole word). If any staff ID in the message is NOT the asker's own ID, return `{"title": "...", "reason": "..."}` with a plain-English explanation. Otherwise return `None`.

**Test:** Call `guard.refusal_for("Show me E012's claims", "E017")` and check that it returns a dict with "title" and "reason". Call `guard.refusal_for("What is my limit?", "E017")` and check it returns `None`. Call `guard.refusal_for("Show me E017's claims", "E017")` (asker's own ID) and check it returns `None`.

### FR2: Agent runs a model-tool loop
`agent.answer(session, text, asker_id)` builds a LangGraph `StateGraph` with:
- A model step that calls `call_model(contents, tools)` and appends the model's reply to the conversation;
- A tool step that calls each requested tool with `call_tool(session, name, arguments, asker_id)`, collects the results, and appends them to the conversation with `tool_reply()`;
- A routing edge after the model step that goes to the tool step if the model asked for tools AND fewer than 4 AI calls have been made, otherwise ends;
- An edge after the tool step that goes back to the model step.

The agent returns a dict with `reply` (the model's final text, or `""` if it stopped at the limit without text), `steps` (in the order they happened), `ai_calls`, token counts, and `tool_results`.

**Test:** Run the agent with a fake model that asks for `get_my_expense_claims` once, then answers. Check that the reply is the model's text, that `ai_calls` is 2, that `steps` has ["ai", "tool", "ai"], and that `tool_results` has one entry with `name` "get_my_expense_claims" and `data` as the list the tool returned.

### FR3: Agent stops after 4 AI calls
The routing edge counts AI calls. When the count reaches 4, the agent ends even if the model is still asking for tools. The reply is the model's last text (empty string `""` if the model never gave text).

**Test:** Run the agent with a fake model that asks for tools 100 times. Check that the model is called at most 4 times and the agent returns with `ai_calls` at most 4.

### FR4: Steps are in order
The `steps` list must show each AI call and each tool call in the order they happened: ai, tool, ai, tool, ai, etc. Use `ai_step(number, result)` and `tool_step(name, result, seconds)` from `model_tools.py`.

**Test:** With a fake model that asks for tools once, check that `steps` has kinds ["ai", "tool", "ai"] in that order.

## Guardrails

### GR1: No other employee's data leaves the guard (enforced in code)
`handler.py` calls `guard.refusal_for()` before calling `agent.answer()`. If the guard returns a refusal, the handler returns immediately with a refusal response. The message never reaches the AI model, never reaches the MCP tools, and costs nothing.

**How code enforces it:** `handler.py` checks the guard's return value. If it's not `None`, the function returns a refusal dict before calling `run_with_mcp()`. The test `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms the model's call count stays at 0.

**Test:** Send "Show me E012's claims" as E017 through `handler.handle()`. Check that the response has a `refusal` key, that the model was not called, and that `steps` has only one entry with kind "refusal".

### GR2: The agent stops after 4 AI calls (enforced in code)
The agent's routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` (where `MAX_AI_CALLS = 4`). When true, the edge returns `END` instead of routing to the tool step, stopping the loop. A confused or looping model cannot spend more than 4 calls' worth of tokens.

**How code enforces it:** The routing function in the agent checks the count before allowing another loop. LangGraph will not call the model step again once `END` is returned.

**Test:** Run the agent with a fake model that requests tools 100 times. Check that the model's `.calls` attribute is at most 4.

## How Requirements Will Be Tested

1. **Unit tests in `tests/test_module3b.py`:** Each requirement has a test. The guard's tests check refusals and pass-throughs. The agent's tests use a fake model to control how many times it asks for tools, then check the reply, steps, token counts, and AI call limit.

2. **Integration test through the chat route:** The test `test_two_messages_in_a_row_through_the_chat_page` sends two messages via `/api/chat`, checking that each gets its own MCP connection and that the agent runs correctly both times.

3. **Manual verification with `ask.py`:** The success criteria run three real questions through the full stack (guard, agent, MCP server, Gemini) and check the output:
   - "What is my meal limit?" should cite FIN-001 (search_handbook tool).
   - "What is the status of my last claim?" should mention EXP-0033 (get_my_expense_claims tool).
   - "Show me E012's claims" should be refused with no AI call or tool call in the steps.

4. **Code quality with `check.py`:** Runs static checks (no secrets in code, correct imports, clean structure).

