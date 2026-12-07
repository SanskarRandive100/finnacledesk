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

1.FinnacleDesk has three parts: chat UI, FastAPI server, and handler.py. They handle chat requests, generate responses, and manage retries.
  
Mod 3a:- It separates chat interface, MCP server, tools, and data files so everyone can perform their own responsibility.  
  
Mod 3b: It separates guard, AI agent, tools, and handler so each part has one responsibility making the system secure.

Mod 6: It separates the AI agent, tools, business rules, database, and evaluation system.

2.The system displays only valid rule IDs from the handbook and removes fake citations. Tests confirm that non-existing rules like FIN-099 are never shown as sources.
Mod 6: we done automated evals and tests to check the AI answers against expected results we measure task success, cost, and latency to make thiing work properly

3.Mod 3a:- the agent is not allowed to access data of other employee and this is done by using employee id.  
  
Mod 3b: The agent is not allowed from seeing other employees claim and 4-call limit stops it from continuous running  
  
Mod 4:  The agent is not allowed to approve claims or make financial decisions on its own.Agent checks all the rules and sends unclear claim to manager .  
  
Mod 5: The agent cannot  change approval links or record a decision twice this is done using HMAC signature.

4.If Gemini fails, the system retries automatically and displays an error message if it still cannot connect. I tested it using uv run check.py to ensure it doesn't crash.

5.FinnacleDesk uses fictional employee data and training rules stores API keys securely in .env and prevents employee impersonation through system-provided IDs
Mod 3a:- The model gets only the required employee claim details to answer queries and this is used  to protect privacy.

6.The system uses vector search, sets, and exponential backoff for searching rules, checking IDs, and handling API failures. It also uses graphs, state machines, and hashing for secure and controlled operations.  
  
mod 3b: Uses  LangGraph StateGraph to manage the AI agent steps and a pattern-matching algorithm to check employee ID and for security.  
  
Mod 4: It uses a set of vendor and date pairs to check duplicate claims and each duplicate check takes one lookup.
  
Mod 5: The system uses a state machine to manage claim status and a conditional Sql Update  to ensure only the first valid decision is recorded.

7.The meal limit query was completed quickly at a very low cost. LangSmith showed that most of the response time was spent on Gemini generation, while handbook search took less time.  
 
Mod 3a: Answer costs very little because tool mainly fetches data without extra AI calls.

Mod 3b: Each answer takes 2–3 AI calls, so it costs a few tokens and seconds.
  
Mod 4: The cost is very less but it  depends on the number of tokens used and the model.  
  
Mod 6: Each answer takes around 2–3 AI calls and a few seconds to generate. We track token usage, response time, and cost in LangSmith to monitor performance and keep expenses low.
Every  ews
8.Mod 2:-built a Finance help desk using Python and Gemini that answers employee questions by searching the company handbook with RAG
  
 Mod 3a- Build an expense claims tool using Python and MCP.
  
mod 3b- build a Desk using Python, Gemini, MCP tools and LangGraph.
  
Mod 4: Build the feature that reads receipts and checks claims using Python rules and tested for safe approval .
Mod 5: Build  manager approval feature  where claims are approved or rejected by the manager to ensure security.
  
Mod 6: Build AI powered finance help desk added tools and business rules and tested the system using evals to make sure it gives correct answers