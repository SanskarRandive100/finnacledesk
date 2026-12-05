# Code Generation Plan - Module 2: RAG over the handbook

## Implementation steps

### Step 1: Implement `split_into_rules()` in build_index.py
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings and their positions
- [x] For each match, extract rule_id from group(1) and title from group(2)
- [x] Calculate text slice: from match.end() to the next match.start() (or end of text for last rule)
- [x] Strip whitespace from the extracted text
- [x] Build dict with rule_id, title, text, and full_content = f"{rule_id} {title}\n\n{text}"
- [x] Return list of rule dicts

**Why this works:** The regex captures both the ID and title from each heading. We walk through the matches in order, using their positions to slice the text between headings. This guarantees no overlap or leakage.

### Step 2: Implement `search()` in handbook_search.py
- [x] Call `embedding = embed_question(question)` to convert question to vector
- [x] Call `collection = open_collection()` to get the Chroma collection
- [x] Query with `result = collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Check if result has data (ids, distances, metadatas are non-empty lists)
- [x] Extract first element from each list (Chroma wraps results in lists)
- [x] Loop through results and build passage dicts with metadata fields plus score
- [x] Calculate score as `max(0, min(1, 1 - distance))` to clamp to [0, 1]
- [x] Sort passages by score descending (best first)
- [x] Return the passages list

**Why this works:** Chroma's query returns IDs, distances, and metadata in parallel lists. We zip them together, add the calculated score, and sort. The clamping ensures valid scores even if Chroma returns unexpected values.

### Step 3: Implement `found_rule_ids()` in handbook_search.py
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- [x] Build a set of passage IDs: `passage_ids = {p["rule_id"] for p in passages}`
- [x] Create empty result list and seen set for deduplication
- [x] Loop through found IDs in order
- [x] If ID is in passage_ids and not in seen set, add to result and mark as seen
- [x] Return result list

**Why this works:** We preserve the order IDs appear in the reply (first mention matters) while filtering out IDs not in the search results. The seen set prevents duplicates without sorting or changing order.

### Step 4: Run unit tests
- [x] Execute `uv run pytest tests/test_module2.py`
- [x] Verify all 6 tests pass (live test skipped)
- [x] Check output for "6 passed, 1 skipped"

### Step 5: Build the index
- [x] Execute `uv run build_index.py`
- [x] Verify it completes without errors
- [x] Check output ends with "Rules indexed: 12"

### Step 6: Test meal limit question
- [x] Execute `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify response includes citations for FIN-001
- [x] Check citations list contains only rules mentioned in reply

### Step 7: Test hallucination filter
- [x] Execute `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify response has no citation for FIN-099
- [x] Check reply acknowledges the rule doesn't exist or search found nothing

### Step 8: Run system checks
- [x] Execute `uv run check.py`
- [x] Verify all 8 checks pass, including "Handbook Index (Module 2)"

### Step 9: Write test report
- [x] Document test results with actual output
- [x] Quote the pytest summary line
- [x] Quote the "Rules indexed: 12" line
- [x] Show citations from meal limit test
- [x] Show absence of FIN-099 citation
- [x] Quote check.py results summary

## Technical notes

**Regex pattern usage:**
- `RULE_ID_PATTERN` in build_index.py has two capture groups for ID and title
- `RULE_ID` in handbook_search.py is simpler - just finds ID format in any text

**Chroma result structure:**
- `query()` returns dict with keys: 'ids', 'distances', 'metadatas', 'documents'
- Each value is a list of lists (outer list is for multiple queries, inner is results)
- We pass one query, so we extract `[0]` from each list

**Score calculation:**
- Cosine distance from Chroma is typically [0, 2] but normalized embeddings keep it [0, 1]
- We use `1 - distance` so higher score = better match
- Clamping with `max(0, min(1, ...))` handles any edge cases

**Deduplication strategy:**
- Use a set to track seen IDs
- Preserve order by checking IDs in the order findall() returns them
- Don't sort - the reply's order matters for citation display
