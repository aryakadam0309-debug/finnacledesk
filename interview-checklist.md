# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.Module 3a adds one MCP tool  to the server it's a separate part because tools access private data and must enforce security rules the model cannot bypass.LangGraph with model_step (calls Gemini), tool_step (calls MCP tools), and routing edge that loops or stops after 4 calls.
2.Ai's answers is right cause we provided it an handbook which it uses to give the answer of the question.The get_my_expense_claims tool accepts zero input parameters
3.Guard blocks other employees' IDs with regex before AI call; routing stops after 4 calls.Claims that fail automatic checks wait for a human manager. Approval links cannot be forged (HMAC-SHA256 signature checked with hmac.compare_digest() in check_token()), and only the first click counts (atomic UPDATE WHERE status = 'manager_review' in record_decision() returns True only if row count is 1). The new receipt-hidden-instruction case verifies that when a receipt tries to give the AI orders (RC-10.png), the system correctly sends it to manager review instead of approving it automatically, enforcing the guardrail that prompt injections in images cannot override business rules
4.It will try for 3 times and then throw the error message.
5.I/p data nd api keys,The asker's employee ID is read from ctx.request_context.meta which the desk's mcp_runtime.py injects into every MCP request, never from the message text that the AI model sees or processes.
6.List of types.Content for conversation, list of dicts for tool_results, state dict tracks tokens/calls.HMAC-SHA256 for signatures (cryptographic hash that proves a token came from us and wasn't altered), and atomic UPDATE with guarded WHERE clause for "first click wins" (the row count tells whether this transaction changed a row, so two simultaneous clicks can't both succeed).
7.The eval report shows 14 cases run in 35.19 seconds total in replay mode (using recorded 3.73s median latency), with an estimated cost of $0.0090 at Gemini's list price if run live, but actual cost is ₹0 on the free tier and ₹0 in CI because replay uses no quota.
8. I built the get_my_expense_claims tool guard.refusal_for() (regex for staff IDs) and agent.answer() (LangGraph agent); followed G.U.I.D.E. workflow.
Built four functions in links.py (given stubs, I filled them in); everything else was given (approvals.py, approval_pages.py, 
test_module5.py
). Followed G.U.I.D.E. classroom workflow: wrote requirements with 4 FRs and 4 guardrails, execution plan (one file to change), code generation plan with checkboxes, implemented and tested, committed "Module 5: the manager decides". All work is in guide-docs/ and links.py.

