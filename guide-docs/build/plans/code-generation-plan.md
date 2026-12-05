# Code Generation Plan - Module 1: call_gemini()

## Implementation Steps

### Step 1: Create inner retry function
- [x] Define `_make_call()` helper function inside `call_gemini()`
- [x] Apply `@retry` decorator with `stop=stop_after_attempt(3)` and `wait=wait_exponential(multiplier=1, min=1, max=4)`
- [x] Inside `_make_call()`: create Gemini client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content()` with `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object from `_make_call()`

**Why an inner function?** The retry decorator needs to wrap just the API call, but we also need to track the total time outside the retries. An inner function lets us separate these concerns cleanly.

### Step 2: Track total duration
- [x] Record start time with `time.time()` before calling `_make_call()`
- [x] Call `_make_call()` inside a try-except block
- [x] Calculate duration as `time.time() - start_time` after the call completes (success or final failure)

**Why track outside the retry?** The user waits for all retries and waits between them, so the duration must include everything.

### Step 3: Extract response data on success
- [x] Get reply text with `response.text or ""` (handles None case)
- [x] Extract token counts from `response.usage_metadata`:
  - `prompt_token_count` → `input_tokens`
  - `candidates_token_count` → `output_tokens`
  - `total_token_count` → `total_tokens`
- [x] Build and return the result dict with `reply`, `usage_metadata`, and `duration`

**Why rename the fields?** The API uses `prompt_token_count` but our handler expects `input_tokens`. The mapping makes the interface consistent.

### Step 4: Handle retry exhaustion
- [x] Catch `tenacity.RetryError` (raised when all retry attempts fail)
- [x] Raise `GeminiAPIError` with message "Failed to reach Gemini after 3 attempts"
- [x] Ensure duration is still calculated and included if needed for debugging

**Why catch RetryError specifically?** Tenacity wraps all retry failures in this exception type, making it easy to detect when we've exhausted attempts.

### Step 5: Verify implementation
- [x] Check that `@traceable` decorator line above function signature remains unchanged
- [x] Verify no print statements or logging of the API key
- [x] Confirm function signature and docstring are preserved
- [x] Ensure all imports needed (time, tenacity decorators) are already present in file

