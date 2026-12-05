# Execution Plan - Module 1: call_gemini()

## Files to Change

### 1. `gemini_client.py` (modify)
Fill the body of `call_gemini(message_text, system_instruction)` function. This is the only production code change needed.

**What changes:**
- Replace `raise NotImplementedError(...)` with the implementation
- Create Gemini client with API key from environment
- Call `client.models.generate_content()` with proper parameters
- Extract response text and token counts
- Apply retry decorator with exponential backoff
- Track total duration including retries
- Handle errors and raise `GeminiAPIError` after 3 failed attempts

**What stays the same:**
- All imports at the top
- The `MODEL_NAME` constant
- The `GeminiAPIError` class definition
- The `@traceable` decorator line above the function
- The function signature and docstring

## Tests to Run

### Unit tests (fake Gemini)
`uv run pytest tests/test_module1.py` - Runs 7 tests with a fake client:
- Returns the answer text
- Returns real token counts from response
- Sends question and system instruction correctly
- Reports call duration
- Retries on failure
- Gives up after 3 attempts
- Live test (skipped unless RUN_LIVE=1)

### Integration test (real Gemini)
`uv run ask.py "What is FinnacleDesk?" --as E012` - Calls real Gemini API and prints response with token counts

### System validation
`uv run check.py` - Runs all 7 system checks including the chat endpoint test

## What Will NOT Be Done

- No changes to `handler.py`, `main.py`, `ask.py`, `check.py`, or any files in `ui/`
- No modification of `tests/test_module1.py` (it's locked)
- No new dependencies (tenacity, genai, langsmith already in pyproject.toml)
- No logging configuration changes
- No addition of custom retry logic beyond tenacity decorator
- No streaming or async support (simple synchronous call only)
- No token estimation or calculation (use API response only)

## Implementation Approach

This is a single, focused unit of work: implement one function body. The approach:

1. Use tenacity's `@retry` decorator on a helper function that makes the actual API call
2. Wrap the retry logic to track total time including all attempts
3. Convert token field names from API format to output format
4. Catch all exceptions after retries and convert to `GeminiAPIError`

The existing `@traceable` decorator will automatically log the call to LangSmith using the usage_metadata we return.

