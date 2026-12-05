# Requirement Verification Questions - Module 2

## Question 1: Handling malformed headings
If the handbook has a heading that doesn't match the `RULE_ID_PATTERN` exactly (for example, missing asterisks or extra spaces), should `split_into_rules()`:

A. Skip that heading and continue with the next valid rule heading  
B. Raise an error and stop processing  
C. Try to extract the rule ID anyway with relaxed parsing  
D. Other (please describe)

**Recommended:** A - Skip that heading and continue  
**Reason:** The pattern is given and the saved handbook has 12 rules that match it. Non-matching headings are likely section headers, not rules.

[Answer]: A

---

## Question 2: Score boundary enforcement
When converting Chroma's cosine distance to a score (1 - distance), if the calculated score falls outside [0, 1] due to floating-point precision, should we:

A. Clamp it to [0, 1] using max(0, min(1, score))  
B. Leave it as-is and trust Chroma's distances are always valid  
C. Raise an error if the score is out of range  
D. Other (please describe)

**Recommended:** A - Clamp it to [0, 1]  
**Reason:** Floating-point arithmetic can produce values like -0.0000001 or 1.0000001. Clamping is defensive and matches the requirement "kept between 0 and 1".

[Answer]:A

---

## Question 3: Rule ID extraction order
When `found_rule_ids()` finds multiple mentions of the same rule ID in the reply (for example, "FIN-001" appears twice), should the returned list:

A. Include each rule ID only once, at the position of its first mention  
B. Include the rule ID multiple times, once per mention  
C. Include it once, but at the position of its last mention  
D. Other (please describe)

**Recommended:** A - Include each rule ID only once, at first mention  
**Reason:** The requirement says "in the order the reply first names them", and showing a citation once per rule makes more sense for the UI.

[Answer]:A

---

## Question 4: Case sensitivity in rule ID matching
When `found_rule_ids()` looks for rule IDs in the reply, should it:

A. Match case-insensitively (fin-001 matches FIN-001)  
B. Match case-sensitively (only FIN-001 matches FIN-001)  
C. Normalize the reply to uppercase before matching  
D. Other (please describe)

**Recommended:** B - Match case-sensitively  
**Reason:** The handbook uses uppercase rule IDs (FIN-001), the RULE_ID pattern is `[A-Z]+-\d{3}`, and Gemini should return proper uppercase IDs. Case-sensitive matching is simpler and matches the pattern.

[Answer]:B

---

## Question 5: Empty or whitespace-only rule text
If a rule's text (the content between its heading and the next heading) is empty or only whitespace, should `split_into_rules()`:

A. Include the rule with empty text in the results  
B. Skip that rule entirely  
C. Raise an error  
D. Other (please describe)

**Recommended:** A - Include the rule with empty text  
**Reason:** The requirement says "with spaces trimmed", implying empty text is valid. If it happens, the embedding and search will handle it. The saved handbook has no such rules, so this is an edge case.

[Answer]:A

---

## Assumptions

1. **The handbook structure is stable:** Each rule starts with a heading matching `RULE_ID_PATTERN` (### **FIN-001 Title**), and rule text ends at the next heading or end of file.

2. **ChromaDB returns valid distances:** The collection uses cosine distance, which should always be in [0, 2]. Converting to similarity score (1 - distance) gives values in [-1, 1], but valid cosine distances give [0, 1].

3. **Gemini returns uppercase rule IDs:** When the reply cites a rule, it uses the format from the handbook (FIN-001), not variations like fin-001 or Fin-001.

4. **TOP_K is sufficient:** The constant TOP_K=5 means search returns at most 5 passages, which is enough for the handler to give Gemini context.

5. **The saved handbook has exactly 12 rules:** The test expects 12 rules, and the saved file `handbook/finance-policy.md` contains FIN-001, FIN-003, FIN-004, FIN-005, FIN-006, FIN-007, FIN-008, FIN-009, FIN-010, FIN-011, FIN-014, and AUTO-001.

6. **No partial rule ID matches:** The pattern `\b[A-Z]+-\d{3}\b` with word boundaries ensures we don't match "XFIN-001" or "FIN-0011".
