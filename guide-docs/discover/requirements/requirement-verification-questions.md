# Module 3b: Requirement Verification Questions

## Assumptions

Before writing the requirements, here are the assumptions I'm making based on the code and task:

1. **Staff ID format:** The pattern E followed by digits (e.g., E012, E017) is the only format for employee IDs in the system. Case-insensitive matching (e.g., e012 matches E012) is required.

2. **Guard scope:** The guard only checks for staff IDs other than the asker's own. It does NOT check for invalid questions, PII, or other content policy issues—just the staff ID guardrail.

3. **Agent scope:** The agent is a simple loop with no memory between messages, no clarification questions back to the user, and no allow-list for which tools can run. Each message starts fresh.

4. **Tool availability:** The agent can use any tool the MCP server provides (currently `search_handbook` and `get_my_expense_claims`). The model decides which tools to call; the agent doesn't restrict them.

5. **Stop condition:** The agent stops when EITHER (a) the model returns text without requesting tools, OR (b) 4 AI calls have been made (even if the model still wants to call more tools).

6. **State tracking:** The LangGraph state must track the conversation (list of Gemini Content objects), the number of AI calls, token counts, the final reply text, the steps list, and the tool results.

## Questions

### Q1: When the guard finds another employee's ID, what should the refusal message say?
A. "You may only ask about your own claims."  
B. "Questions about other employees are not allowed."  
C. "For privacy reasons, I can only answer questions about your own account."  
D. Other (please describe)

**Recommended:** C — it explains the reason (privacy) in plain words the student's facilitator would approve.

[Answer]: D "Refuse it if any staff ID in the message is not the asker's own."

---

### Q2: If a message contains multiple staff IDs, including the asker's own AND another employee's, should the guard refuse it?
A. Yes, refuse it—any mention of another employee's ID is blocked.  
B. No, allow it—the asker's own ID is in the message.  
C. Depends on the question's intent (requires parsing the question).  
D. Other (please describe)

**Recommended:** A — the guardrail is "names a staff ID other than the asker's," so if E017 says "Compare my claims to E012's," that names E012 and must be refused.

[Answer]:D "Refuse it if any staff ID in the message is not the asker's own."

---

### Q3: Should the guard match staff IDs only as whole words, or anywhere in the text?
A. Whole words only—"E012" but not "FILE012" or "CASE012."  
B. Anywhere in the text—if the pattern appears, refuse it.  
C. Only when followed by specific keywords like "claims" or "expenses."  
D. Other (please describe)

**Recommended:** A — a word boundary check (`\bE\d+\b`, case-insensitive) avoids false positives like file names.

[Answer]: D"The letter E, in capitals or not, followed by three or four digits, as a whole word." Why: Kiro has recommended "E and 1 or more digits", which is looser than our staff IDs need and could refuse a harmless message."

---

### Q4: When the agent hits the 4-call limit, what should the reply be?
A. The model's last text response (empty string "" if the model only asked for tools and never gave text).  
B. A fallback message like "I couldn't complete the answer. Please contact the Finance team."  
C. The last tool result, formatted as text.  
D. Other (please describe)

**Recommended:** A — the success criteria say the agent returns `reply` with the model's final text, and the tests expect `""` when there is no text. `handler.py` already shows "I couldn't answer that here" when the reply is empty.

[Answer]: D"Stop, even if there is no reply yet. The given handler.py turns an empty reply into 'Please contact the Finance team'."

---

### Q5: Should the agent track which tools were called and their results, separately from the conversation?
A. Yes—keep a separate `tool_results` list with `{"name": tool_name, "data": tool_data}` for each call.  
B. No—the conversation (list of Content objects) is enough.  
C. Only track tool names, not their results.  
D. Other (please describe)

**Recommended:** A — the success criteria and `handler.py` both show that the agent must return `tool_results` so the handler can extract citations. The conversation list goes to Gemini, but the tool_results list goes to the handler.

[Answer]: A

---

### Q6: If a tool call fails (e.g., the MCP server raises an error), should the agent stop or continue?
A. Stop immediately and return the error.  
B. Continue and pass the error to the model as a function_response, letting the model decide.  
C. Retry the tool call once, then stop if it fails again.  
D. Other (please describe)

**Recommended:** B — `model_tools.tool_step()` already handles errors by showing them in the step, and `tool_reply()` accepts exceptions. The model should see the error and decide whether to try another tool or answer without it.

[Answer]: D"Tell the model. The given tool_reply() and tool_step() already handle a failed tool."

