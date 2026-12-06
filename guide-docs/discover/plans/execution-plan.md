# Module 3b: Execution Plan

## Files to Change

This module changes only two files:

### 1. `guard.py` (add ~20 lines)
Fill the body of `refusal_for(text, asker_id)`:
- Use a regex to find all staff IDs in the message: `\b[Ee]\d{3,4}\b` (the letter E, case-insensitive, followed by 3 or 4 digits, as a whole word).
- Normalize them to uppercase for comparison.
- If any found ID is not equal to `asker_id`, return `{"title": "Privacy restriction", "reason": "For privacy reasons, I can only answer questions about your own account."}`.
- Otherwise return `None`.

### 2. `agent.py` (add ~100 lines)
Fill the body of `answer(session, text, asker_id)`:
- Import LangGraph: `from langgraph.graph import StateGraph, END`.
- Import the helpers: `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`.
- Define a state dict (TypedDict) with keys: `conversation` (list of Content), `tools` (list), `asker_id` (str), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `reply` (str), `steps` (list), `tool_results` (list).
- Define `model_step(state)` that:
  - Calls `call_model(state["conversation"], state["tools"])`.
  - Appends the model's Content to `conversation`.
  - Increments `ai_calls` and adds tokens.
  - Appends `ai_step(state["ai_calls"], result)` to `steps`.
  - If the model returned text (no tool calls), saves it to `reply`.
  - Returns the updated state.
- Define `tool_step(state)` that:
  - For each tool call in the last message, calls `call_tool(session, name, args, asker_id)` and records the result.
  - Appends each tool result to `tool_results` as `{"name": name, "data": data}`.
  - Appends `tool_step(name, result, seconds)` to `steps`.
  - Builds a tool reply message with `tool_reply()` and appends it to `conversation`.
  - Returns the updated state.
- Define `route_after_model(state)` that:
  - If `ai_calls >= MAX_AI_CALLS`, return `END`.
  - If the last message has tool calls, return `"tool_step"`.
  - Otherwise return `END`.
- Build the graph:
  - Add nodes: `graph.add_node("model_step", model_step)` and `graph.add_node("tool_step", tool_step)`.
  - Add edges: `graph.set_entry_point("model_step")`, `graph.add_conditional_edges("model_step", route_after_model)`, `graph.add_edge("tool_step", "model_step")`.
  - Compile: `app = graph.compile()`.
- Run the graph with initial state and return the final state's dict with the required keys.

## Tests to Write

No new tests. The locked test file `tests/test_module3b.py` has all the tests this module needs.

## What Will NOT Be Done

The following are in the full build that the facilitator shows, but are NOT part of this module:
- **Conversation memory between messages:** Each message starts fresh.
- **Clarification questions back to the user:** The agent runs to completion without asking for more input.
- **YAML allow-list for tools:** The agent can use any tool the MCP server provides.
- **Streaming the reply:** The agent returns the complete answer.
- **Custom error messages per tool:** Tool errors are passed to the model as-is.

## Order of Work

1. Fill `guard.py` with the regex check and refusal logic.
2. Fill `agent.py` with the LangGraph state, steps, routing edge, and graph setup.
3. Run `uv run pytest tests/test_module3b.py` to verify the tests pass.
4. Run the three manual success criteria with `ask.py`.
5. Run `uv run check.py` to verify code quality.

