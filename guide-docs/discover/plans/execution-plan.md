# Execution Plan - Module 2: RAG over the handbook

## Files to change

### 1. `build_index.py` - Add `split_into_rules()` function
**What:** Implement the function that parses the cleaned handbook text into 12 rule passages.

**How:** 
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings with their positions
- For each heading, extract rule_id (group 1) and title (group 2)
- Slice the text from the end of this heading to the start of the next heading (or end of string)
- Strip whitespace from the text
- Build the dict with `rule_id`, `title`, `text`, and `full_content = f"{rule_id} {title}\n\n{text}"`
- Return the list of dicts

**Lines changed:** Approximately 15-20 lines to replace the `raise NotImplementedError` at line 80

### 2. `handbook_search.py` - Add `search()` function
**What:** Implement semantic search that returns the TOP_K closest passages with scores.

**How:**
- Call `embedding = embed_question(question)` to get the question vector
- Call `collection = open_collection()` to get the Chroma collection
- Query with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract `ids`, `distances`, `metadatas` from the result (Chroma returns lists of lists)
- Build a list of passage dicts, each with metadata fields plus `score = max(0, min(1, 1 - distance))`
- Sort by score descending
- Return the list

**Lines changed:** Approximately 15-20 lines to replace the `raise NotImplementedError` at line 51

### 3. `handbook_search.py` - Add `found_rule_ids()` function
**What:** Filter rule IDs from Gemini's reply to include only those the search found.

**How:**
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- Build a set of rule IDs from the passages list: `{p["rule_id"] for p in passages}`
- Walk through the found IDs, keeping only those in the set, using a seen set to deduplicate
- Return the ordered, filtered list

**Lines changed:** Approximately 8-10 lines to replace the `raise NotImplementedError` at line 61

## Tests to run

### Unit tests
**Command:** `uv run pytest tests/test_module2.py`  
**What it checks:** All 6 test functions pass (the live test is skipped by default)
- Handbook splits into 12 rules
- Each rule has correct structure and boundaries
- Search returns closest passage first with high score
- Passages are sorted best-first with valid scores
- Only found rule IDs are kept
- Made-up rules don't appear as sources

### Build index
**Command:** `uv run build_index.py`  
**What it checks:** The index builds successfully and reports "Rules indexed: 12"

### End-to-end meal question
**Command:** `uv run ask.py "What is my meal limit?" --as E012`  
**What it checks:** Reply cites FIN-001, and citations list contains only FIN-001 (or other rules the reply mentions)

### End-to-end hallucination check
**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`  
**What it checks:** No citation appears for FIN-099 (the non-existent rule)

### System check
**Command:** `uv run check.py`  
**What it checks:** All 8 checks pass, including the new "Handbook Index (Module 2)" check

## What we will NOT do

- **No changes to the given helpers:** `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()` in `build_index.py` stay as-is
- **No changes to `open_collection()` or `embed_question()`** in `handbook_search.py`
- **No changes to `handler.py`:** It already has the RAG flow - search, build context, call Gemini, filter citations
- **No changes to `main.py`, `ui/`, or `tests/test_module2.py`** (the test file is locked)
- **No changes to dependencies:** `chromadb` stays at 1.5.9 as pinned
- **No new features:** Just the three required functions, no extra error handling or logging beyond what exists

## Summary

This is a focused change: three functions in two files. The existing infrastructure (download, embed, store, handler, UI) already works. We're filling in the missing pieces that turn raw handbook text into searchable passages and filter Gemini's citations to show only real sources.

**Order of work:** 
1. `split_into_rules()` first (it's needed to build the index)
2. `search()` second (it uses the index)
3. `found_rule_ids()` third (it filters the search results)
4. Run all tests to verify
