# Requirements Verification Questions - Module 2

## Understanding the RAG system

I've read the existing code, the handbook with 12 rules (FIN-001 through FIN-014, plus AUTO-001), the test file, and handler.py. Here are my questions about the three functions before I write the requirements:

---

### Question 1: Rule text extraction boundaries
When extracting a rule's text in `split_into_rules()`, the rule starts after its heading (e.g., "### FIN-001 Meals") and ends at the next heading. Should the text include:

**A.** Only the content up to the next `###` heading (rule boundary)  
**B.** Content including any subsections within the rule (like bullet lists under ">" quotes)  
**C.** Strip all quote markers (">") and clean extra whitespace  
**D.** Other (please describe)

**Recommended:** A and C together - extract all content from the heading to the next `###`, and strip quote markers since `clean_markdown()` removes some but not all formatting artifacts.

**Reasoning:** The handbook has rules with quoted bullet lists (e.g., FIN-001 has "> * Grade 1: ₹1,500"). These are part of the rule's content. The test checks that FIN-001's text contains "2,500" and doesn't contain "FIN-003", confirming we stop at the next heading.

[Answer]: A and C

---

### Question 2: Score calculation from Chroma distance
Chroma's `query()` returns `distances` as a list. The score should be `1 - distance`, clamped between 0 and 1. Should we:

**A.** Use `max(0, min(1, 1 - distance))` to ensure the range  
**B.** Assume Chroma distances are always between 0 and 1, so just use `1 - distance`  
**C.** Handle potential None or negative distances with a fallback  
**D.** Other (please describe)

**Recommended:** A - explicit clamping is safer and matches the requirement "kept between 0 and 1".

**Reasoning:** Cosine distance should be [0, 2] in theory, but Chroma normalizes embeddings. Explicit bounds prevent edge cases and satisfy the spec exactly.

[Answer]: A

---

### Question 3: Rule ID extraction order in `found_rule_ids()`
The spec says "in the order the reply first names them." If a reply says "Per FIN-003, see FIN-001, and FIN-003 again", should we:

**A.** Return ["FIN-003", "FIN-001"] (deduplicated, first mention order)  
**B.** Return ["FIN-003", "FIN-001", "FIN-003"] (all mentions, with duplicates)  
**C.** Return in sorted order like ["FIN-001", "FIN-003"]  
**D.** Other (please describe)

**Recommended:** A - deduplicate, keeping first-mention order.

**Reasoning:** The spec says "first names them", implying we care about the order IDs appear, not how many times. The test shows only unique IDs in the result. Handler.py builds citations from this list, and duplicates would cause duplicate citation entries.

[Answer]: A

---

### Question 4: Handling empty search results
If `search()` is called but the collection is empty or query fails, should we:

**A.** Return an empty list `[]`  
**B.** Raise an exception  
**C.** Return TOP_K passages with score 0  
**D.** Other (please describe)

**Recommended:** A - return an empty list and let handler.py deal with the "no passages" case.

**Reasoning:** Handler.py already checks `if passages:` and falls back to the basic system instruction when there are no passages. Raising an exception would break the flow. The test uses a fake index with 4 rules, so we know queries will succeed there.

[Answer]: A

---

### Question 5: RULE_ID_PATTERN vs RULE_ID in the two files
`build_index.py` has `RULE_ID_PATTERN = re.compile(r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*', re.MULTILINE)` for finding headings.  
`handbook_search.py` has `RULE_ID = re.compile(r"\b[A-Z]+-\d{3}\b")` for finding IDs in text.

Should `found_rule_ids()` use:

**A.** The existing `RULE_ID` pattern in `handbook_search.py` to find all IDs in the reply  
**B.** A different pattern  
**C.** Parse the reply some other way  
**D.** Other (please describe)

**Recommended:** A - use the existing `RULE_ID` pattern with `findall()`, then filter and order.

**Reasoning:** The pattern is already defined in the file, matches the rule ID format exactly, and the test confirms it works (finds "FIN-099" and "FIN-001" in the reply text).

[Answer]: A

---

### Question 6: Full content format for embedding
Each rule's `full_content` should be `f"{rule_id} {title}\n\n{text}"`. Should we:

**A.** Use exactly that format  
**B.** Add extra context like "Rule: FIN-001 Meals"  
**C.** Include only the text without the ID and title  
**D.** Other (please describe)

**Recommended:** A - match the docstring format exactly.

**Reasoning:** The docstring is explicit. The test checks `meals["full_content"].startswith("FIN-001 Meals")`, confirming the format. Gemini embeds this content, so having the ID and title helps with semantic matching.

[Answer]: A

---

## Assumptions

Based on the code review, I'm assuming:

1. **The handbook has exactly 12 rules** in the saved copy (`handbook/finance-policy.md`), matching the test expectation.

2. **Chroma returns results as dict** with keys `ids`, `distances`, `metadatas`, `documents` - standard Chroma format for `query()`.

3. **Passage metadata** already includes `rule_id`, `title`, `text`, and `source` because `build_index.py` stores them in `metadatas` when calling `collection.add()`.

4. **The `embed_question()` and `open_collection()` functions** are production-ready and I should use them as-is without modification.

5. **Handler.py expects the passages list** to have dicts with keys: `rule_id`, `title`, `text`, `source`, and `score`.

6. **No special error handling needed** beyond returning empty results - handler.py and the caller handle missing index or failed queries.

Please confirm these assumptions or correct any that are wrong.
