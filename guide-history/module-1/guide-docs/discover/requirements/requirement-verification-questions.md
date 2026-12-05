# Requirement Verification Questions - Module 1

## Question 1: Retry behavior on different error types
When Gemini returns an error, should we retry all error types, or only transient errors like 503/429/500?

A. Retry all exceptions from Gemini (simplest approach, matches the tests)  
B. Retry only specific HTTP status codes (503, 429, 500, 502)  
C. Retry only exceptions with "overloaded" or "rate limit" in the message  
D. Other (please describe)

**Recommended:** A - The test uses a generic `RuntimeError`, so retrying all exceptions keeps it simple and matches what the tests expect.

[Answer]: A

---

## Question 2: Return value when response has no text
If Gemini returns a response object but `response.text` is empty or None, what should `call_gemini()` return?

A. Return empty string "" for reply (matches the docstring: "'' if there is none")  
B. Raise GeminiAPIError because an empty response is considered a failure  
C. Retry the call, treating it as a temporary issue  
D. Other (please describe)

**Recommended:** A - The docstring explicitly says the reply should be `""` if there is none. No retry needed.

[Answer]: A

---

## Question 3: Duration measurement across retries
The function must return how long the call took. Should this duration include:

A. Only the final successful attempt  
B. All attempts combined, including failed retries and wait times  
C. Only the network time, excluding waits between retries  
D. Other (please describe)

**Recommended:** B - The user needs to know the real wall-clock time their employee waited, which includes all retries and waits.

[Answer]: B

---

## Question 4: Error message in GeminiAPIError
When all 3 attempts fail, what message should the GeminiAPIError contain?

A. A generic message like "Gemini unavailable after 3 attempts"  
B. The specific error message from the last failed attempt  
C. All error messages from all 3 attempts concatenated  
D. Other (please describe)

**Recommended:** A - Keeps it simple and consistent. The handler turns it into a user-friendly message anyway.

[Answer]: D "A short message such as 'Failed to reach Gemini after 3 attempts'; handler.py turns it into the friendly reply. Nothing logs the key or the settings."

---

## Question 5: Logging during retries
Should the function log each retry attempt?

A. Yes, log each attempt at INFO level for visibility  
B. Yes, but only at DEBUG level to reduce noise  
C. No logging, let tenacity handle it  
D. Other (please describe)

**Recommended:** C - The logger is already set up in the module. Keep the implementation simple and let tenacity manage retry behavior. Add logging only if debugging is needed later.

[Answer]: C

---

## Assumptions

1. **Gemini API response structure:** I assume `response.text` contains the answer text, and `response.usage_metadata` has the three token count fields as named in the tests (prompt_token_count, candidates_token_count, total_token_count).

2. **API key location:** The key is in `.env` as `GEMINI_API_KEY`, already loaded by `load_dotenv()` at module level.

3. **Tenacity version:** The project uses tenacity for retries. I'll use the decorators specified in the rules: `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`.

4. **Thread safety not required:** Since handler.py calls this synchronously for each message, no special thread-safety measures are needed.

5. **No streaming:** The function returns the complete response at once, not streaming chunks.

