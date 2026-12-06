# Test Report - Module 2: RAG over the handbook

## Unit Tests

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** ✓ PASS

**Output:**
```
======================== 6 passed, 1 skipped in 1.37s =========================
```

All 6 tests passed:
- `test_the_handbook_splits_into_its_12_rules` - Verified 12 rules extracted with valid IDs
- `test_each_rule_has_its_id_title_and_text` - FIN-001 contains "2,500", doesn't contain "FIN-003"
- `test_the_closest_rule_comes_first` - FIN-003 ranks first with score > 0.99
- `test_passages_are_best_first_with_all_their_fields` - Scores descending, all in [0, 1], all fields present
- `test_only_rule_ids_the_search_found_are_kept` - Filters out FIN-099, keeps FIN-001
- `test_a_made_up_rule_is_never_shown_as_a_source` - Handler citations exclude made-up rules

The live test (requires real API key and index) was skipped as expected.

## Index Building

**Command:** `uv run build_index.py`

**Result:** ✓ PASS

**Key output lines:**
```
2026-12-05 16:52:27,805 - __main__ - INFO - ✓ Index building complete!
2026-12-05 16:52:27,805 - __main__ - INFO -   - Handbook: handbook\finance-policy.md
2026-12-05 16:52:27,805 - __main__ - INFO -   - Index: chroma_data/
2026-12-05 16:52:27,805 - __main__ - INFO -   - Rules indexed: 12
```

The handbook was downloaded, cleaned, split into 12 rules, embedded with Gemini, and stored in ChromaDB successfully.

## End-to-End: Meal Limit Question

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✓ PASS

**Key findings:**
- **Search:** Found 5 passages, best match score 0.72
- **Reply:** Mentioned FIN-001 and HR-017
- **Citations:** Only FIN-001 appears (HR-017 not in search results, correctly filtered out)

**Citations output:**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
    "source": "FinWorks Finance Policy",
    "score": 0.72
  }
],
"confidence": {
  "level": "verified",
  "score": 0.72
}
```

**Verification:** The reply mentions HR-017, but it doesn't appear in citations because the search didn't find it. Only FIN-001 is shown as a source. ✓

## End-to-End: Hallucination Filter

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✓ PASS

**Key findings:**
- **Reply:** "The handbook passages provided do not cover rule FIN-099. Please ask the Finance team."
- **Citations:** None (key `"citations"` not present in response)
- **Confidence:** `"level": "unsure"` with note "The answer cites no handbook rule."

**Output:**
```json
{
  "reply": "The handbook passages provided do not cover rule FIN-099. Please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Verification:** FIN-099 (non-existent rule) does not appear in citations. The system correctly filtered it out. ✓

## System Checks

**Command:** `uv run check.py`

**Result:** ✓ PASS

**Output:**
```
Results: 8/8 checks passed

✓ All checks passed! FinnacleDesk is ready to use.
```

All checks passed:
1. All .env settings have values
2. GET / returns the chat page
3. GET /api/employees returns staff list
4. POST /api/chat returns reply, steps, usage
5. Gemini answers test question
6. LangSmith tracing is configured
7. handle() returns a reply
8. Handbook index exists ← **New check for Module 2**

## Summary

All tests pass. The three functions work correctly:

1. **`split_into_rules()`** - Parses 12 rules from the handbook, each with clean boundaries
2. **`search()`** - Finds relevant passages by semantic similarity, scores in [0, 1], best first
3. **`found_rule_ids()`** - Filters out hallucinated rule IDs, shows only real sources

The RAG system successfully:
- Answers questions from handbook content (FIN-001 for meal limits)
- Shows only rules the search actually found as citations
- Prevents hallucinated rules (FIN-099) from appearing as sources
- Marks answers as "verified" when good matches exist, "unsure" when no rules are cited
