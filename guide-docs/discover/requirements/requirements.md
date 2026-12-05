# Requirements - Module 2: RAG over the handbook

## Goal
Make FinnacleDesk answer finance questions from the company handbook instead of from Gemini's general knowledge. The finance team must be able to verify every answer, so the desk shows only real rule IDs as sources, never made-up ones like FIN-099.

## Functional Requirements

### FR1: Split handbook into searchable passages
**What:** The `split_into_rules()` function in `build_index.py` parses the cleaned handbook text and returns one passage per rule (12 rules total).

**How:** Use the given `RULE_ID_PATTERN` regex to find each rule heading (e.g., "### FIN-001 Meals"). Extract the rule ID (group 1) and title (group 2). The rule's text runs from the end of its heading to the start of the next `###` heading (or end of file), with leading/trailing whitespace trimmed. Return a list of dicts with keys: `rule_id`, `title`, `text`, and `full_content` formatted as `f"{rule_id} {title}\n\n{text}"`.

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks we get 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` checks FIN-001 contains "2,500" (from its own text) and doesn't contain "FIN-003" (the next rule), confirming we stop at the right boundary.

### FR2: Search by semantic similarity
**What:** The `search()` function in `handbook_search.py` finds the TOP_K (5) closest handbook passages to a question, ordered by relevance, with a score showing how close each one is.

**How:** Call `embed_question()` to convert the question to a vector, then `open_collection()` to get the Chroma collection. Query it with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`. For each result, build a dict with the metadata fields (`rule_id`, `title`, `text`, `source`) plus a `score` calculated as `max(0, min(1, 1 - distance))` to clamp it between 0 and 1. Return the list sorted by score descending (best first).

**Test:** `test_the_closest_rule_comes_first()` checks that FIN-003 ranks first when the fake embedder points at it, with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` confirms descending score order, all scores in [0, 1], and all required fields present.

### FR3: Filter out made-up rule IDs
**What:** The `found_rule_ids()` function in `handbook_search.py` extracts the rule IDs that Gemini's reply mentions AND that the search actually found, in the order the reply first names them.

**How:** Use the existing `RULE_ID` regex pattern to find all rule IDs in the reply text with `findall()`. Build a set of rule IDs from the passages list for fast lookup. Walk through the found IDs in order, keeping only those that appear in the passages set, and deduplicate (each ID appears once, at its first mention). Return the filtered, ordered list.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` checks that if passages contain FIN-001 and FIN-003, but the reply mentions "FIN-099 and FIN-001", only FIN-001 is returned. `test_a_made_up_rule_is_never_shown_as_a_source()` confirms handler.py uses this to build citations, so FIN-099 (not in passages) doesn't appear as a source.

## Guardrails

### GR1: No rule text leakage between passages
**Prevention:** Each rule's text must stop at the next `###` heading. The regex finds all headings, and we slice the text between consecutive heading positions.

**Test:** `test_each_rule_has_its_id_title_and_text()` explicitly checks that FIN-001's text does NOT contain "FIN-003", which would indicate text leakage.

### GR2: Score range enforcement
**Prevention:** Clamp the score with `max(0, min(1, 1 - distance))` to guarantee the [0, 1] range, even if Chroma returns unexpected distance values.

**Test:** `test_passages_are_best_first_with_all_their_fields()` asserts `all(0.0 <= s <= 1.0 for s in scores)`.

### GR3: Made-up rule IDs never shown as sources
**Prevention:** `found_rule_ids()` filters IDs against the passages list. Handler.py builds citations only from these filtered IDs, so a hallucinated rule like FIN-099 can't appear.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` mocks the full flow and confirms FIN-099 (mentioned in the reply but not in passages) is excluded from citations.

## How each requirement will be tested

1. **Unit tests in `tests/test_module2.py`** cover each function: splitting (2 tests), searching (2 tests), filtering (2 tests). They use the saved handbook, a fake embedder, and a throwaway Chroma collection, so no API key is needed.

2. **Integration test with `uv run build_index.py`** builds the real index from the handbook and must end with "Rules indexed: 12", confirming `split_into_rules()` works in production.

3. **End-to-end test with `uv run ask.py "What is my meal limit?" --as E012`** exercises the full RAG flow: search finds FIN-001, handler.py filters IDs, citations list only FIN-001.

4. **Hallucination test with `uv run ask.py "What does rule FIN-099 say?" --as E012`** confirms no citation appears for the non-existent rule.

5. **System check with `uv run check.py`** verifies the handbook index exists and all endpoints work.

## Summary
Three plain Python functions turn the handbook into a searchable knowledge base: split it into passages (FR1), find the closest ones by meaning (FR2), and show only real sources (FR3). The guardrails ensure clean boundaries (GR1), valid scores (GR2), and no hallucinated sources (GR3). Tests cover each function in isolation and the full RAG pipeline end-to-end.
