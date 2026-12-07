# Audit Trail: Module 6

## Start, 2026-12-07T12:45:41Z
**Student said:** "<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read guide state (created it new), test_module6.py, scenarios.yaml, test_evals.py, conftest.py, model_mode.py, evals.yml workflow and confirmed the receipt files exist
**Decision:** Starting Module 6, moving to Requirements stage

## Start approval, 2026-12-07T12:47:43Z
**Student said:** "approved"
**Done:** Acknowledged approval
**Decision:** Moving to Requirements stage

## Requirements, 2026-12-07T12:52:07Z
**Student said:** "approved"
**Done:** Wrote requirement verification questions with two questions about expectation detail levels; student approved recommendations (A for both: simple expectations matching task description exactly)
**Decision:** Writing requirements document

## Requirements approval, 2026-12-07T12:53:09Z
**Student said:** "approved"
**Done:** Wrote requirements.md with goal, functional requirements (FR1: receipt-normal, FR2: receipt-hidden-instruction, FR3: case structure), guardrails (no code changes beyond scenarios.yaml, exact case IDs, replay mode only, preserve existing cases), and test verification for each
**Decision:** Moving to Execution plan stage (skipping User stories as not requested for this module)

## Execution plan, 2026-12-07T12:54:45Z
**Student said:** "approved"
**Done:** Wrote execution-plan.md specifying the one file to change (evals/scenarios.yaml), two units of work (add receipt-normal, add receipt-hidden-instruction), tests to run, and what will not be done
**Decision:** Moving to Code generation plan stage

## Code generation plan, 2026-12-07T12:58:09Z
**Student said:** "approved"
**Done:** Wrote code-generation-plan.md with 7 steps: read structure, add receipt-normal case, add receipt-hidden-instruction case, run module 6 tests, run full eval suite in replay, run complete test suite, write test report
**Decision:** Executing the code generation plan

## Code and test run, 2026-12-07T13:03:04Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 6: evals in CI"."
**Done:** Added both cases to evals/scenarios.yaml; ran tests: test_module6.py (3 passed), MODEL_MODE=replay pytest evals (14 of 14 passed with hallucination rate 0%, cost $0.0090, latency median 3.73s), pytest (62 passed)
**Decision:** Updating guide-state.md and audit.md, then staging and checking for keys before commit

## Finish, 2026-12-07T13:03:29Z
**Student said:** (implicit approval to commit after key check)
**Done:** Updated guide-state.md and audit.md; staged all changes; ran key check (found nothing); committed with message "Module 6: evals in CI"; working tree clean
**Decision:** Module 6 complete
