"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply
from model_tools import tool_step as make_tool_step  # rename to avoid conflict with node name

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state, tracking the conversation and counters."""
    conversation: list  # list of types.Content
    tools: list  # the MCP tools available
    asker_id: str  # who is asking
    session: ClientSession  # the MCP session
    ai_calls: int  # how many times we called the model
    input_tokens: int  # total input tokens
    output_tokens: int  # total output tokens
    total_tokens: int  # total tokens
    reply: str  # the model's final text answer
    steps: list  # the "What I did" lines
    tool_results: list  # the tool results for citations


async def model_step(state: State) -> State:
    """Call the model and update the conversation."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Append the model's reply to the conversation
    state["conversation"].append(result["content"])
    
    # Update counters
    state["ai_calls"] += 1
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # Add the step
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # If the model gave a text answer (not just tool calls), save it
    if result["text"]:
        state["reply"] = result["text"]
    
    return state


async def tool_step(state: State) -> State:
    """Call the tools the model requested and add their results to the conversation."""
    # Get the last message (the model's reply with tool calls)
    last_message = state["conversation"][-1]
    tool_calls = [p.function_call for p in last_message.parts if p.function_call]
    
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
        except Exception as e:
            result = e
        
        seconds = round(time.time() - start, 2)
        
        # Store the call and result for the tool_reply message
        calls_and_results.append((call, result))
        
        # If successful, add to tool_results for citations
        if not isinstance(result, Exception):
            state["tool_results"].append({"name": call.name, "data": result})
        
        # Add the step (use the imported helper, renamed to avoid conflict)
        state["steps"].append(make_tool_step(call.name, result, seconds))
    
    # Build the tool reply message and append it to the conversation
    tool_message = tool_reply(calls_and_results)
    state["conversation"].append(tool_message)
    
    return state


def route_after_model(state: State) -> str:
    """Decide where to go after the model step: to tools, or end."""
    # Stop if we've hit the limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Check if the model asked for tools
    last_message = state["conversation"][-1]
    has_tool_calls = any(p.function_call for p in last_message.parts)
    
    if has_tool_calls:
        return "tool_step"
    else:
        return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get the available tools
    tools = await list_tools(session)
    
    # Initialize the conversation with the user's message
    conversation = [types.Content(role="user", parts=[types.Part(text=text)])]
    
    # Create the initial state
    initial_state: State = {
        "conversation": conversation,
        "tools": tools,
        "asker_id": asker_id,
        "session": session,
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "reply": "",
        "steps": [],
        "tool_results": [],
    }
    
    # Build the graph
    graph = StateGraph(State)
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step)
    graph.set_entry_point("model_step")
    graph.add_conditional_edges("model_step", route_after_model)
    graph.add_edge("tool_step", "model_step")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
