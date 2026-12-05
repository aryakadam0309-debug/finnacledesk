# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py`
**Function:** `split_into_rules(text)`  
**Lines:** ~54-62 (the NotImplementedError block)

**Changes:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings in the text
- For each match, extract rule_id (group 1) and title (group 2)
- Calculate text boundaries: from end of current heading to start of next heading (or end of text)
- Extract and strip the text content
- Build the full_content string
- Return list of rule dictionaries

**Why here:** This is the only place that needs to understand the handbook's structure. The rest of the system works with the parsed rules.

### 2. `handbook_search.py`
**Function:** `search(question)`  
**Lines:** ~54-61 (the NotImplementedError block)

**Changes:**
- Call `embed_question(question)` to get the query vector
- Call `open_collection()` to get the ChromaDB collection
- Call `collection.query()` with the embedding, requesting `n_results=TOP_K`
- Extract results: metadatas, distances
- For each result, build a passage dict with metadata fields plus calculated score
- Calculate score as `max(0.0, min(1.0, 1.0 - distance))`
- Return the list of passage dicts (already in best-first order from ChromaDB)

**Why here:** This function bridges the question to ChromaDB and formats the results for the handler.

**Function:** `found_rule_ids(reply, passages)`  
**Lines:** ~64-70 (the NotImplementedError block)

**Changes:**
- Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply
- Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- Iterate through the found IDs in reply order
- Keep only IDs that are in the passages set
- Use a set to track already-seen IDs (avoid duplicates)
- Return the filtered list

**Why here:** This function ensures citation integrity by filtering Gemini's response against actual search results.

## Tests to Write

No new test files needed. All tests exist in `tests/test_module2.py`:
- `test_the_handbook_splits_into_its_12_rules()` - validates splitting
- `test_each_rule_has_its_id_title_and_text()` - validates rule boundaries
- `test_the_closest_rule_comes_first()` - validates search ranking
- `test_passages_are_best_first_with_all_their_fields()` - validates search structure
- `test_only_rule_ids_the_search_found_are_kept()` - validates filtering
- `test_a_made_up_rule_is_never_shown_as_a_source()` - validates handler integration
- `test_live_the_meal_question_finds_fin_001()` - live test (skipped without RUN_LIVE=1)

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module2.py -v`
2. **Build index:** `uv run build_index.py` (should output "Rules indexed: 12")
3. **CLI test 1:** `uv run ask.py "What is my meal limit?" --as E012` (should cite FIN-001)
4. **CLI test 2:** `uv run ask.py "What does rule FIN-099 say?" --as E012` (should show no FIN-099 citation)
5. **Validation:** `uv run check.py` (all checks should pass)

## What We Will NOT Do

- ❌ Change the given functions: `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()`, `open_collection()`, `embed_question()`
- ❌ Modify `handler.py`, `main.py`, or any files in `ui/`
- ❌ Change the locked test file `tests/test_module2.py`
- ❌ Add or change dependencies (ChromaDB stays at 1.5.9)
- ❌ Create new test files (the existing tests are sufficient)
- ❌ Add logging or print statements that could expose API keys
- ❌ Modify the handbook structure or content

## Implementation Order

1. **First:** `split_into_rules()` - Foundation for everything else. Test with `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()`.

2. **Second:** `search()` - Needs the index built by step 1. Test with `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()`.

3. **Third:** `found_rule_ids()` - Pure Python function, no dependencies. Test with `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()`.

4. **Finally:** Integration testing with `build_index.py`, `ask.py`, and `check.py`.

## Estimated Scope

**Lines of code:** ~40 lines total across three functions  
**Complexity:** Low to medium - mostly string parsing and list comprehensions  
**Risk areas:** 
- Regex boundary handling in `split_into_rules()`
- Understanding ChromaDB query result structure in `search()`
- Order preservation and deduplication in `found_rule_ids()`
