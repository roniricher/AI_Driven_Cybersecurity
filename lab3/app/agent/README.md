# dlp-email-scanner-agent

## 1. Agent Name

**dlp-email-scanner-agent**

---

## 2. Agent Purpose

The purpose of this agent is to act as a **Data Loss Prevention (DLP) Email Scanner** that inspects a built-in dataset of 20 fictional emails (each containing a sender, recipient, and body) for sensitive data exposure using a structured Python tool.

As a technical task specification for the agent's system prompt, the agent is designed to:
- Always invoke the `scan_emails_for_dlp` tool when the user asks to scan emails, check for sensitive data, detect phone numbers, or validate credit card numbers.
- Select the appropriate `rule_filter` argument (`"all"`, `"phone"`, or `"credit_card"`) based on the user's request.
- Rely strictly on the structured, summarized output returned by the tool and never invent email IDs, counts, or raw email contents.
- Present findings clearly using masked values only, preserving the separation of responsibilities between tool execution and natural-language reasoning.

---

## 3. Agent Tools

This agent exposes **one tool** using the AG2 single-agent `functions=[...]` pattern:

### 3.1 `scan_emails_for_dlp(rule_filter="all")`

- **What it does:**  
  Scans the in-memory dataset of 20 fictional emails (`EMAIL_DATASET`) for DLP violations using two rules:
  1. **Israeli Phone Number Detection (`PHONE_NUMBER`)** via regular expression (`PHONE_REGEX`).
  2. **Credit Card Number Detection (`CREDIT_CARD_LUHN`)** via candidate regular expression (`CARD_CANDIDATE_REGEX`) followed by checksum validation using the **Luhn algorithm** (`luhn_check`) to filter out false positives.

- **Expected Input:**
  - `rule_filter` (`str`, optional, default `"all"`): Controls which DLP rules are executed. Accepted values are:
    - `"all"` – runs both phone number and credit card (Luhn) checks.
    - `"phone"` – runs only the Israeli phone number regex check.
    - `"credit_card"` – runs only the credit card regex and Luhn validation check.

- **Returned Output:**  
  A structured JSON-serializable dictionary containing:
  - `total_emails_scanned` (`int`): Total number of emails inspected (`20`).
  - `rule_filter_applied` (`str`): Normalized filter used for the scan.
  - `emails_with_violations` (`int`): Number of emails that triggered at least one rule.
  - `total_phone_matches` (`int`): Total count of detected phone numbers.
  - `total_credit_card_matches` (`int`): Total count of Luhn-valid credit card numbers.
  - `findings` (`list[dict]`): Per-email summary containing `email_id`, `sender`, `recipient`, `rules_triggered`, and `matches` with masked values (e.g., `***-6789`, `****-****-****-0366`) so raw sensitive data is not exposed.

---

## 4. Example Interaction

```text
User: Scan all emails for DLP violations and summarize the findings.

[Chainlit Tool Step: scan_emails_for_dlp]
Input:  {"rule_filter": "all"}
Output: {
    Here’s a quick summary of the DLP scan results for the full dataset:

    | Metric | Count |
    |--------|-------|
    | Emails scanned | **20** |
    | Emails that contained at least one violation | **11** |
    | Phone‑number matches (DLP events) | **9** |
    | Credit‑card (Luhn) matches (DLP events) | **6** |
    | **Total DLP events (phone + credit‑card matches)** | **15** |

    So, the dataset has **11 emails** with DLP violations, amounting to **15 individual DLP events** (9 phone numbers and 6 credit‑card numbers). If you need a deeper dive—e.g., which specific emails triggered which rules—just let me know!
}

Agent: Here is the DLP scan summary across all 20 emails:
- **Total emails scanned:** 20
- **Emails with violations:** 11
- **Phone number matches:** 7
- **Luhn-valid credit card matches:** 5

All findings are reported using masked values only. Note that invalid card-like
numbers (such as those in emails #5, #10, and #17) were filtered out by the Luhn
checksum validation.

User: Check the email dataset only for valid credit cards using the Luhn check.

[Chainlit Tool Step: scan_emails_for_dlp]
Input:  {"rule_filter": "credit_card"}
Output: {
  "total_emails_scanned": 20,
  "rule_filter_applied": "credit_card",
  "emails_with_violations": 5,
  "total_phone_matches": 0,
  "total_credit_card_matches": 5,
  "findings": [ ... ]
}

Agent: Scanning for credit cards only found 5 emails containing Luhn-valid card
numbers (emails #3, #7, #11, #14, #18, and #20 — wait, please refer strictly to
the tool output listed above for exact IDs). All card values are masked to show
only the last 4 digits.
```