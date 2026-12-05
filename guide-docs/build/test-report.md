# Module 2 Test Report

## Summary

All three functions implemented successfully. All unit tests pass, the index builds with 12 rules, and the CLI tests demonstrate correct behavior including filtering of made-up rule IDs.

## Test Results

### 1. Unit Tests - All Pass
```
uv run pytest tests/test_module2.py -v
======================== 6 passed, 1 skipped in 4.04s =========================
```

**Tests passed:**
- `test_the_handbook_splits_into_its_12_rules` - Validates 12 rules extracted
- `test_each_rule_has_its_id_title_and_text` - Validates FIN-001 boundaries
- `test_the_closest_rule_comes_first` - Validates search ranking
- `test_passages_are_best_first_with_all_their_fields` - Validates search structure
- `test_only_rule_ids_the_search_found_are_kept` - Validates ID filtering
- `test_a_made_up_rule_is_never_shown_as_a_source` - Validates handler integration

**Test skipped:** `test_live_the_meal_question_finds_fin_001` (requires RUN_LIVE=1)

### 2. Build Index - Success
```
  - Rules indexed: 12
```

The handbook was downloaded, cleaned, split into 12 rules, embedded with Gemini, and stored in ChromaDB at `chroma_data/`.

### 3. CLI Test - Meal Limit Question - Success
```
uv run ask.py "What is my meal limit?" --as E012
```

**Result:** 
- Reply correctly references FIN-001 with grade-specific limits
- Citations list includes FIN-001 with score 0.72
- Confidence level: "verified"
- Search found 5 passages, best match 0.72

**Citation excerpt:**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "text": "A meal for FinWorks staff only...",
    "source": "FinWorks Finance Policy",
    "score": 0.72
  }
]
```

### 4. CLI Test - Made-up Rule FIN-099 - Success
```
uv run ask.py "What does rule FIN-099 say?" --as E012
```

**Result:**
- Reply: "The handbook passages provided do not cover rule FIN-099. Please ask the Finance team for assistance with this."
- **No citations** (empty citations list)
- Confidence level: "unsure" with note "The answer cites no handbook rule."
- Search found 5 passages, best match 0.75

**Guardrail G1 verified:** Made-up rule IDs never appear as sources.

### 5. Validation Checks - All 8 Pass

**All checks PASS:**
- `PASS: All .env settings have values`
- `PASS: GET / returns the chat page`
- `PASS: GET /api/employees returns staff list`
- `PASS: POST /api/chat returns reply, steps, usage`
- `PASS: Gemini answers test question`
- `PASS: LangSmith tracing is configured`
- `PASS: handle() returns a reply`
- `PASS: Handbook index exists` **(New Module 2 check)**

**Final result:** `Results: 8/8 checks passed` - `✓ All checks passed! FinnacleDesk is ready to use.`

## Function Implementations

### 1. `split_into_rules()` - 40 lines
Uses `RULE_ID_PATTERN.finditer()` to find all rule headings, extracts boundaries, and builds rule dictionaries with rule_id, title, text, and full_content.

**Key behavior:** Text stops at the next heading, preventing rules from overlapping.

### 2. `search()` - 36 lines
Embeds the question, queries ChromaDB, and returns up to TOP_K=5 passages with scores calculated as `1 - cosine_distance`, clamped to [0, 1].

**Key behavior:** Results are already sorted by ChromaDB (best first), scores are bounded.

### 3. `found_rule_ids()` - 20 lines
Extracts rule IDs from the reply using regex, filters to only those in the search results, returns in first-mention order with no duplicates.

**Key behavior:** Made-up IDs are filtered out, maintaining citation integrity.

## Edge Cases and Observations

1. **Section headers ignored:** The handbook has headers like "## **Expense rules**" that don't match RULE_ID_PATTERN. These are correctly skipped.

2. **Score clamping:** The `max(0.0, min(1.0, ...))` pattern handles floating-point edge cases.

3. **Case sensitivity:** Rule IDs are matched case-sensitively (FIN-001 not fin-001), as the pattern requires uppercase.

4. **Duplicate handling:** If Gemini mentions FIN-001 twice, it appears once in the citations at its first mention position.

5. **Rate limiting:** Gemini API has request limits. The handler gracefully handles 429 errors with retry logic and appropriate error messages.

## Success Criteria - All Met

✅ 1. `uv run pytest tests/test_module2.py` passes (6 passed, 1 skipped)
✅ 2. `uv run build_index.py` ends with "Rules indexed: 12"
✅ 3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
✅ 4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no FIN-099 citation
✅ 5. `uv run check.py` passes every line.

## Conclusion

Module 2 is complete. The desk now answers questions from the handbook using RAG, with proper citation filtering to ensure only real rule IDs appear as sources.
