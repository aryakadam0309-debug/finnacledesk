# Requirements - Module 2: RAG over the handbook

## Goal

Add retrieval-augmented generation (RAG) to FinnacleDesk so it answers finance questions from the company handbook instead of from Gemini's general knowledge. The desk must show only real rule IDs as sources, never made-up ones.

## Functional Requirements

### FR1: Split handbook into searchable passages
The function `split_into_rules(text)` in `build_index.py` extracts individual rules from the handbook text.

**Input:** Cleaned handbook text as a string.

**Output:** A list of dictionaries, one per rule, in handbook order. Each dictionary contains:
- `rule_id`: The rule identifier (e.g., "FIN-001")
- `title`: The rule title (e.g., "Meals")
- `text`: The rule's content, from after the heading to before the next heading, whitespace trimmed
- `full_content`: The text to embed, formatted as `"{rule_id} {title}\n\n{text}"`

**Behavior:**
- Use the given `RULE_ID_PATTERN` regex: `### \*\*([A-Z]+-\d{3}) (.+?)\*\*`
- Extract rule_id from group 1, title from group 2
- Extract text from after the heading line to the start of the next heading (or end of handbook)
- Skip headings that don't match the pattern (section headers)
- Include rules with empty text after trimming

**Test:** `test_the_handbook_splits_into_its_12_rules()` expects exactly 12 rules with unique IDs matching the pattern. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 contains "2,500" but not "FIN-003".

### FR2: Search handbook by semantic similarity
The function `search(question)` in `handbook_search.py` finds the most relevant handbook passages for a question.

**Input:** Question text as a string.

**Output:** A list of up to TOP_K (5) passage dictionaries, ordered by relevance (best match first). Each dictionary contains:
- `rule_id`: From the passage metadata
- `title`: From the passage metadata  
- `text`: From the passage metadata
- `source`: From the passage metadata
- `score`: Relevance score from 0.0 to 1.0, calculated as `1 - cosine_distance`, clamped to [0, 1]

**Behavior:**
- Call `embed_question(question)` to get the question's embedding vector
- Call `open_collection()` to get the ChromaDB collection
- Query the collection with the embedding, requesting TOP_K results
- For each result, calculate score = max(0, min(1, 1 - distance))
- Return passages ordered by score descending

**Test:** `test_the_closest_rule_comes_first()` verifies the fake embedder points to FIN-003 and it ranks first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` checks descending order and all required fields.

### FR3: Filter citations to real rule IDs only
The function `found_rule_ids(reply, passages)` in `handbook_search.py` extracts rule IDs from Gemini's reply that actually came from the search.

**Input:** 
- `reply`: Gemini's response text
- `passages`: The list of passage dictionaries from `search()`

**Output:** A list of rule IDs (strings) that appear in the reply AND in the passages, in the order they first appear in the reply, with no duplicates.

**Behavior:**
- Use the RULE_ID regex pattern `\b[A-Z]+-\d{3}\b` to find all rule IDs in the reply (case-sensitive)
- Build a set of rule IDs present in passages
- Keep only IDs found in both the reply and the passages set
- Return in first-appearance order, each ID appearing once

**Test:** `test_only_rule_ids_the_search_found_are_kept()` gives a reply mentioning FIN-099 and FIN-001, with passages containing only FIN-001 and FIN-003, expecting only ["FIN-001"] returned. `test_a_made_up_rule_is_never_shown_as_a_source()` verifies handler citations exclude FIN-099.

## Non-Functional Requirements

### NFR1: Use existing infrastructure
- Use the given `RULE_ID_PATTERN` and `embed_question()`, `open_collection()` functions as-is
- ChromaDB version remains pinned at 1.5.9
- No changes to `handler.py`, `main.py`, `ui/`, or the locked test file

### NFR2: No API key exposure
- Functions work with fake embedders in tests (no key needed for unit tests)
- Never log or print API keys

## Guardrails

### G1: Made-up rule IDs never appear as sources
**Risk:** Gemini may hallucinate rule IDs like FIN-099 that don't exist in the handbook. If shown as sources, the finance team can't verify the answer.

**Enforcement:** `found_rule_ids()` acts as a filter: only IDs present in the search results can appear as citations. The handler uses this filtered list to build the citations section.

**Test:** Success criterion #4 runs `ask.py "What does rule FIN-099 say?"` and verifies no citation for FIN-099 appears.

### G2: Rule text boundaries are correct
**Risk:** If a rule's text includes the next rule's heading, the passages will contain wrong information.

**Enforcement:** `split_into_rules()` stops each rule's text at the next heading that matches `RULE_ID_PATTERN`. The regex search finds the start position of each heading, and text extraction uses these boundaries.

**Test:** `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 text doesn't contain "FIN-003".

### G3: Search scores are bounded
**Risk:** Invalid scores could break confidence calculations in the handler.

**Enforcement:** `search()` clamps each score to [0, 1] using `max(0, min(1, score))` after calculating `1 - distance`.

**Test:** `test_passages_are_best_first_with_all_their_fields()` checks all scores satisfy `0.0 <= s <= 1.0`.

## How Requirements Are Tested

| Requirement | Test Method |
|-------------|-------------|
| FR1 - Split into 12 rules | `test_the_handbook_splits_into_its_12_rules()` - counts rules and validates IDs |
| FR1 - Rule boundaries | `test_each_rule_has_its_id_title_and_text()` - checks FIN-001 content |
| FR2 - Search ranking | `test_the_closest_rule_comes_first()` - verifies best match ranks first |
| FR2 - Score and fields | `test_passages_are_best_first_with_all_their_fields()` - validates structure |
| FR3 - Filter rule IDs | `test_only_rule_ids_the_search_found_are_kept()` - FIN-099 excluded |
| FR3 - Handler integration | `test_a_made_up_rule_is_never_shown_as_a_source()` - citations check |
| All functions | `uv run build_index.py` ends with "Rules indexed: 12" |
| All functions | `uv run ask.py` with meal question cites FIN-001 |
| All functions | `uv run check.py` passes all 8 checks |

## Success Criteria

1. All tests in `tests/test_module2.py` pass (live test skipped without RUN_LIVE=1)
2. Building the index completes with 12 rules indexed
3. Meal limit question returns FIN-001 citation
4. FIN-099 question returns no FIN-099 citation
5. All validation checks pass
