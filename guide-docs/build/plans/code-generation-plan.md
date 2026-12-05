# Code Generation Plan - Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] Store each match's start position, rule_id (group 1), and title (group 2)
- [x] For each rule, determine text boundaries: from match.end() to next match.start() (or end of text)
- [x] Extract text using slice, strip whitespace
- [x] Build full_content string as `f"{rule_id} {title}\n\n{text}"`
- [x] Create dict with rule_id, title, text, full_content
- [x] Return list of all rule dicts

**What this does:** Parses the handbook text using the given regex pattern to extract 12 rules, each with their ID, title, and content. Each rule's text stops at the next heading, preventing rules from swallowing each other.

## Step 2: Test `split_into_rules()`
- [x] Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
- [x] Run `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`
- [x] Verify 12 rules extracted, FIN-001 contains "2,500" but not "FIN-003"

**What this tests:** The handbook splits correctly and rule boundaries are accurate.

## Step 3: Implement `search()` in `handbook_search.py`
- [x] Call `embedding = embed_question(question)` to get query vector
- [x] Call `collection = open_collection()` to get ChromaDB collection
- [x] Call `results = collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract `metadatas = results['metadatas'][0]` and `distances = results['distances'][0]`
- [x] For each index i, build passage dict:
  - Copy all fields from metadatas[i]
  - Calculate score: `max(0.0, min(1.0, 1.0 - distances[i]))`
- [x] Return list of passage dicts

**What this does:** Converts a question to a vector, queries the ChromaDB collection, and returns up to 5 passages ranked by similarity. The score is 1 minus cosine distance, clamped to [0, 1].

## Step 4: Test `search()`
- [x] Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
- [x] Run `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`
- [x] Verify FIN-003 ranks first with score > 0.99, all fields present, scores descending

**What this tests:** Search returns the most relevant passages first with correct scores and structure.

## Step 5: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- [x] Build set of valid IDs: `valid_ids = {p["rule_id"] for p in passages}`
- [x] Create empty list `result` and empty set `seen`
- [x] For each rule_id in the findall results (in order):
  - If rule_id in valid_ids and rule_id not in seen:
    - Append to result
    - Add to seen
- [x] Return result

**What this does:** Extracts rule IDs from Gemini's reply, filters to only those that the search actually found, returns them in first-mention order with no duplicates.

## Step 6: Test `found_rule_ids()`
- [x] Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
- [x] Run `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`
- [x] Verify FIN-099 is filtered out, only FIN-001 returned

**What this tests:** Made-up rule IDs never appear in the filtered list.

## Step 7: Run all unit tests
- [x] Run `uv run pytest tests/test_module2.py -v`
- [x] Verify all 6 tests pass (live test skipped)
- [x] Quote the summary line

**What this tests:** All three functions work correctly together.

## Step 8: Build the index
- [x] Run `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created

**What this tests:** The split function works with real handbook and embedding pipeline.

## Step 9: Test through CLI - Meal limit question
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify response includes FIN-001 in citations
- [x] Verify all cited rules appear in the reply text
- [x] Check confidence level is "verified" or "partial"

**What this tests:** End-to-end flow with real Gemini API finds correct rule.

## Step 10: Test through CLI - Made-up rule question
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation for FIN-099 appears
- [x] Verify confidence level indicates uncertainty

**What this tests:** Guardrail G1 - made-up rules never appear as sources.

## Step 11: Run validation checks
- [x] Run `uv run check.py`
- [x] Verify all 8 checks pass
- [x] Quote each PASS line

**What this tests:** Complete system integration including handbook index.

## Step 12: Write test report
- [x] Document all test results with actual output quotes
- [x] Confirm all success criteria met
- [x] List any observations or edge cases discovered

**What this delivers:** Evidence that the module is complete and working.
