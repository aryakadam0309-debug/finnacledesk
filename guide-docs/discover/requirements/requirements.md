# Requirements - Module 1: call_gemini()

## Goal
Implement `call_gemini(message_text, system_instruction)` to send user questions to Google's Gemini AI model and return the response with accurate token usage data. This completes the missing piece that connects FinnacleDesk to the AI backend.

## Functional Requirements

### FR1: Send question to Gemini
Call the Gemini API using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()` with the specified model name, message text, and system instruction in a `GenerateContentConfig`.

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the correct API call structure.

### FR2: Return response with real token counts
Extract the answer text from `response.text` (empty string if None) and token counts from `response.usage_metadata` (prompt_token_count, candidates_token_count, total_token_count). Return a dict with keys: `reply`, `usage_metadata` (with input_tokens, output_tokens, total_tokens), and `duration`.

**Test:** `test_it_returns_the_answer` checks the reply field. `test_it_returns_the_real_token_counts` verifies the token counts come from the API response.

### FR3: Retry on failure
If the API call fails for any reason, retry up to 3 attempts total, waiting exponentially longer between attempts (tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`). The duration must include all retry time.

**Test:** `test_a_failure_is_retried` checks that one failure leads to a second attempt. `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before giving up.

### FR4: Raise error after all retries fail
If all 3 attempts fail, raise `GeminiAPIError` with a short message like "Failed to reach Gemini after 3 attempts". The handler converts this to a user-friendly reply.

**Test:** `test_it_gives_up_after_three_attempts` expects a `GeminiAPIError` after 3 failures.

### FR5: Track total duration
Measure and return the wall-clock time the entire operation took, including all retry attempts and waits, in seconds.

**Test:** `test_it_reports_how_long_the_call_took` checks that duration is a non-negative number.

## Guardrails

### G1: Never expose the API key
The key is read from the environment using `os.getenv("GEMINI_API_KEY")`. The function must never print, log, or write the key to any file.

**Enforcement:** Environment variable access only. No logging of the key. Final check: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` before commit.

### G2: Use real token counts only
Token counts must come from `response.usage_metadata`. Never estimate, calculate, or invent token counts. LangSmith's cost tracking depends on accurate numbers.

**Enforcement:** Direct field access from API response. Test validates the exact values match what the API returns.

### G3: Preserve existing structure
Only modify the body of `call_gemini()`. The `@traceable` decorator, imports, MODEL_NAME, and all other files remain unchanged.

**Enforcement:** Module checklist requires no changes to other files. Tests are locked.

## How Requirements Are Tested

- **Unit tests:** `tests/test_module1.py` runs with a fake Gemini client (no API key needed) to verify retry logic, token extraction, and error handling.
- **Integration test:** `uv run ask.py` sends a real question to Gemini and displays the response with token counts.
- **System validation:** `uv run check.py` verifies the entire flow from chat endpoint through handler to Gemini and back.

