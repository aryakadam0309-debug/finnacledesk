# Module 3b: Code Generation Plan

## Step 1: Fill `guard.py` with the refusal logic
- [x] Import `re` at the top of the file.
- [x] Write a regex pattern to find staff IDs: `\b[Ee]\d{3,4}\b` (matches E or e followed by 3 or 4 digits as a whole word).
- [x] In `refusal_for()`, use `re.findall()` to find all staff IDs in `text`.
- [x] Normalize each found ID to uppercase with `.upper()`.
- [x] Check if any found ID is not equal to `asker_id` (also uppercased for comparison).
- [x] If yes, return `{"title": "Privacy restriction", "reason": "For privacy reasons, I can only answer questions about your own account."}`.
- [x] If no other IDs found, return `None`.

## Step 2: Set up imports and constants in `agent.py`
- [x] Import LangGraph: `from langgraph.graph import StateGraph, END`.
- [x] Import TypedDict: `from typing import TypedDict`.
- [x] Import time for timing tool calls: `import time`.
- [x] Import the model_tools helpers: `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`.
- [x] Import Gemini types: `from google.genai import types`.

## Step 3: Define the state TypedDict
- [x] Create a `State` class that inherits from `TypedDict` with these fields:
  - `conversation`: list (will hold `types.Content` objects)
  - `tools`: list (the MCP tools)
  - `asker_id`: str
  - `session`: object (the MCP session)
  - `ai_calls`: int
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `reply`: str
  - `steps`: list
  - `tool_results`: list

## Step 4: Write the `model_step` function
- [x] Define `async def model_step(state: State) -> State`.
- [x] Call `await call_model(state["conversation"], state["tools"])` and store the result.
- [x] Append `result["content"]` to `state["conversation"]`.
- [x] Increment `state["ai_calls"]` by 1.
- [x] Add `result["usage_metadata"]["input_tokens"]` to `state["input_tokens"]`.
- [x] Add `result["usage_metadata"]["output_tokens"]` to `state["output_tokens"]`.
- [x] Add `result["usage_metadata"]["total_tokens"]` to `state["total_tokens"]`.
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`.
- [x] If `result["text"]` is not empty (model gave a text answer, not just tool calls), set `state["reply"] = result["text"]`.
- [x] Return `state`.

## Step 5: Write the `tool_step` function
- [x] Define `async def tool_step(state: State) -> State`.
- [x] Get the last message in the conversation (the model's last reply): `last_message = state["conversation"][-1]`.
- [x] Extract the tool calls from it: `tool_calls = [p.function_call for p in last_message.parts if p.function_call]`.
- [x] Create an empty list `calls_and_results = []`.
- [x] For each `call` in `tool_calls`:
  - Start timing: `start = time.time()`.
  - Try to call the tool: `result = await call_tool(state["session"], call.name, call.args, state["asker_id"])`.
  - If it raises an exception, catch it and use the exception as `result`.
  - Calculate elapsed time: `seconds = round(time.time() - start, 2)`.
  - Append `(call, result)` to `calls_and_results`.
  - If result is not an exception, append `{"name": call.name, "data": result}` to `state["tool_results"]`.
  - Append `tool_step(call.name, result, seconds)` to `state["steps"]`.
- [x] Create the tool reply message: `tool_message = tool_reply(calls_and_results)`.
- [x] Append `tool_message` to `state["conversation"]`.
- [x] Return `state`.

## Step 6: Write the routing function
- [x] Define `def route_after_model(state: State) -> str`.
- [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`.
- [x] Get the last message: `last_message = state["conversation"][-1]`.
- [x] Check if it has tool calls: `has_tool_calls = any(p.function_call for p in last_message.parts)`.
- [x] If `has_tool_calls`, return `"tool_step"`.
- [x] Otherwise return `END`.

## Step 7: Build and compile the LangGraph
- [x] Define `async def answer(session: ClientSession, text: str, asker_id: str) -> dict`.
- [x] List the tools: `tools = await list_tools(session)`.
- [x] Create the initial conversation: `conversation = [types.Content(role="user", parts=[types.Part(text=text)])]`.
- [x] Create the initial state dict with all fields set to their starting values (ai_calls=0, tokens=0, reply="", steps=[], tool_results=[], etc.).
- [x] Create the graph: `graph = StateGraph(State)`.
- [x] Add nodes: `graph.add_node("model_step", model_step)` and `graph.add_node("tool_step", tool_step)`.
- [x] Set entry point: `graph.set_entry_point("model_step")`.
- [x] Add conditional edge from model_step: `graph.add_conditional_edges("model_step", route_after_model)`.
- [x] Add edge from tool_step back to model_step: `graph.add_edge("tool_step", "model_step")`.
- [x] Compile the graph: `app = graph.compile()`.
- [x] Run the graph: `final_state = await app.ainvoke(initial_state)`.
- [x] Return a dict with the required keys from `final_state`: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`.

## Step 8: Run the tests
- [x] Run `uv run pytest tests/test_module3b.py` and confirm all tests pass.
- [x] Fix any failures before moving on.

