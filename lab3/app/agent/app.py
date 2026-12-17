import json
import os
import re
from typing import Annotated, Any, Dict, List

import chainlit as cl
from autogen import ConversableAgent
from autogen.events.agent_events import ExecutedFunctionEvent, ExecuteFunctionEvent

# ---------------------------
#  Fictional email dataset (20 records)
# ---------------------------

EMAIL_DATASET: List[Dict[str, Any]] = [
    {
        "id": 1,
        "sender": "dan.levi@example.com",
        "recipient": "support@example.com",
        "body": "Hi, please call me back at 052-3456789 regarding my recent invoice.",
    },
    {
        "id": 2,
        "sender": "noa.cohen@example.com",
        "recipient": "billing@example.com",
        "body": "Thanks for the quick response! Everything is working fine now.",
    },
    {
        "id": 3,
        "sender": "amit.mizrahi@example.com",
        "recipient": "finance@example.com",
        "body": "My Visa card for the renewal is 4532-0151-1283-0366. Let me know once charged.",
    },
    {
        "id": 4,
        "sender": "shira.golan@example.com",
        "recipient": "hr@example.com",
        "body": "Updated my mobile number to +972-54-9876543. Best, Shira.",
    },
    {
        "id": 5,
        "sender": "omer.katz@example.com",
        "recipient": "sales@example.com",
        "body": "Here is an internal tracking number: 1234-5678-9012-3456 (not a real card).",
    },
    {
        "id": 6,
        "sender": "maya.shapiro@example.com",
        "recipient": "team@example.com",
        "body": "Reminder: weekly sync is moved to Thursday at 10:00.",
    },
    {
        "id": 7,
        "sender": "itai.berk@example.com",
        "recipient": "billing@example.com",
        "body": "Please charge Mastercard 5425 2334 3010 9903 or reach me at 050-1122334.",
    },
    {
        "id": 8,
        "sender": "yael.david@example.com",
        "recipient": "legal@example.com",
        "body": "Attached is the draft NDA for your review before Monday.",
    },
    {
        "id": 9,
        "sender": "alon.rosen@example.com",
        "recipient": "support@example.com",
        "body": "Call my office line 03-5551234 if you cannot reach my email.",
    },
    {
        "id": 10,
        "sender": "tamar.fried@example.com",
        "recipient": "orders@example.com",
        "body": "Testing payment failure with card 4111 1111 1111 1112 (should fail Luhn).",
    },
    {
        "id": 11,
        "sender": "guy.avraham@example.com",
        "recipient": "billing@example.com",
        "body": "Alternative Amex number: 378282246310005. Please confirm receipt.",
    },
    {
        "id": 12,
        "sender": "michal.bar@example.com",
        "recipient": "ops@example.com",
        "body": "Deployment window completed with zero errors.",
    },
    {
        "id": 13,
        "sender": "ori.tal@example.com",
        "recipient": "hr@example.com",
        "body": "Emergency contact: 053-7654321 (available 24/7).",
    },
    {
        "id": 14,
        "sender": "liron.mor@example.com",
        "recipient": "finance@example.com",
        "body": "Please refund to Visa 4916338506082832. Thanks!",
    },
    {
        "id": 15,
        "sender": "daniel.s@example.com",
        "recipient": "dev@example.com",
        "body": "Can you review PR #42 before the end of the day?",
    },
    {
        "id": 16,
        "sender": "keren.alon@example.com",
        "recipient": "sales@example.com",
        "body": "Client asked to call 058-4455667 tomorrow morning.",
    },
    {
        "id": 17,
        "sender": "yoni.gil@example.com",
        "recipient": "billing@example.com",
        "body": "Random order ID 9999-8888-7777-6666 looks like a card but fails validation.",
    },
    {
        "id": 18,
        "sender": "rachel.p@example.com",
        "recipient": "support@example.com",
        "body": "Use card 4012888888881881 and call 054-2233445 for verification.",
    },
    {
        "id": 19,
        "sender": "eli.shamir@example.com",
        "recipient": "marketing@example.com",
        "body": "Let's finalize the Q4 campaign slides by Wednesday.",
    },
    {
        "id": 20,
        "sender": "hila.ben@example.com",
        "recipient": "finance@example.com",
        "body": "My landline is 02-6677889 and my backup card is 5105105105105100.",
    },
]

# ---------------------------
#  DLP helpers & tool function
# ---------------------------

PHONE_REGEX = re.compile(r"(?:\+972[-\s]?|0)(?:5\d|[23489])[-\s]?\d{3}[-\s]?\d{4}")
CARD_CANDIDATE_REGEX = re.compile(r"\b(?:\d[ -]*?){13,16}\b")


def luhn_check(number: str) -> bool:
    """Validate a credit card candidate using the Luhn checksum algorithm."""
    digits = [int(d) for d in number if d.isdigit()]
    if not (13 <= len(digits) <= 19):
        return False

    checksum = 0
    for idx, digit in enumerate(reversed(digits)):
        if idx % 2 == 1:
            digit *= 2
            if digit > 9:
                digit -= 9
        checksum += digit
    return checksum % 10 == 0


def mask_card(card_digits: str) -> str:
    """Return a masked credit card string showing only the last 4 digits."""
    return f"****-****-****-{card_digits[-4:]}"


def mask_phone(phone_text: str) -> str:
    """Return a masked phone number showing only the last 4 digits."""
    digits = re.sub(r"\D", "", phone_text)
    return f"***-{digits[-4:]}" if len(digits) >= 4 else "****"


def scan_emails_for_dlp(
    rule_filter: Annotated[
        str,
        "DLP rule filter to apply: 'all' (phones + Luhn credit cards), 'phone', or 'credit_card'.",
    ] = "all",
) -> Dict[str, Any]:
    """Scan the 20-email dataset for phone numbers (regex) and valid credit cards (Luhn)."""
    normalized_filter = rule_filter.lower().strip()
    if normalized_filter not in ("all", "phone", "credit_card"):
        normalized_filter = "all"

    findings: List[Dict[str, Any]] = []
    phone_hits = 0
    card_hits = 0

    for email in EMAIL_DATASET:
        body = email["body"]
        matched_rules: List[str] = []
        masked_matches: List[Dict[str, str]] = []

        if normalized_filter in ("all", "phone"):
            phones = PHONE_REGEX.findall(body)
            if phones:
                matched_rules.append("PHONE_NUMBER")
                for phone in phones:
                    phone_hits += 1
                    masked_matches.append(
                        {"type": "PHONE_NUMBER", "masked_value": mask_phone(phone)}
                    )

        if normalized_filter in ("all", "credit_card"):
            candidates = CARD_CANDIDATE_REGEX.findall(body)
            for candidate in candidates:
                digits_only = re.sub(r"\D", "", candidate)
                if 13 <= len(digits_only) <= 16 and luhn_check(digits_only):
                    matched_rules.append("CREDIT_CARD_LUHN")
                    card_hits += 1
                    masked_matches.append(
                        {"type": "CREDIT_CARD_LUHN", "masked_value": mask_card(digits_only)}
                    )

        if matched_rules:
            findings.append(
                {
                    "email_id": email["id"],
                    "sender": email["sender"],
                    "recipient": email["recipient"],
                    "rules_triggered": sorted(set(matched_rules)),
                    "matches": masked_matches,
                }
            )

    return {
        "total_emails_scanned": len(EMAIL_DATASET),
        "rule_filter_applied": normalized_filter,
        "emails_with_violations": len(findings),
        "total_phone_matches": phone_hits,
        "total_credit_card_matches": card_hits,
        "findings": findings,
    }


# ---------------------------
#  LLM configuration
# ---------------------------

api_base_url = os.getenv("API_BASE_URL")
api_key = os.getenv("API_KEY")
model = os.getenv("MODEL", "openai/gpt-oss-120b")

if not api_key:
    raise RuntimeError(
        "API_KEY is not set. "
        "Set it in your .env file or docker compose environment."
    )

llm_config = {
    "config_list": [
        {
            "model": model,
            "api_key": api_key,
            "base_url": api_base_url,
            "price": [0, 0],
        }
    ],
}

# ---------------------------
#  System prompt & welcome text
# ---------------------------

SYSTEM_PROMPT = """\
You are a DLP (Data Loss Prevention) email scanning agent.
You inspect an in-memory dataset of 20 fictional emails (each with sender,
recipient, and body) using the `scan_emails_for_dlp` tool.

Rules:
1) Always call `scan_emails_for_dlp` whenever the user asks to scan emails,
   check for sensitive data, detect phone numbers, or validate credit cards.
2) Use `rule_filter="phone"` when the user asks only about phone numbers,
   `rule_filter="credit_card"` when the user asks only about credit cards,
   and `rule_filter="all"` for a full scan or general DLP summary.
3) Rely strictly on the structured summary returned by `scan_emails_for_dlp`
   and never invent email IDs, counts, or raw email bodies.
4) Present findings clearly using masked values only.
5) For casual greetings not asking about email scanning, reply briefly and
   offer to scan the email dataset.

Always answer in English.
"""

WELCOME_MESSAGE = """\
Hello. I am the DLP email scanner agent for this lab.

I can scan a 20-email dataset for Israeli phone numbers (via regex) and valid
credit card numbers (via regex + Luhn check) and summarize the results. Try asking:

- Scan all emails for DLP violations and summarize the findings.
- Check the email dataset only for valid credit cards using the Luhn check.
- Which emails contain phone numbers?

When I call a tool, Chainlit displays it as an expandable step.
"""


def _format_content(content: object) -> str:
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, (dict, list, tuple)):
        return json.dumps(content, ensure_ascii=True, indent=2)
    return str(content)


# ---------------------------
#  Chainlit event handlers
# ---------------------------


@cl.on_chat_start
async def on_chat_start():
    """Create the AG2 assistant and store it in the user session."""
    assistant = ConversableAgent(
        name="dlp_email_scanner_agent",
        system_message=SYSTEM_PROMPT,
        llm_config=llm_config,
        human_input_mode="NEVER",
        functions=[scan_emails_for_dlp],
    )

    cl.user_session.set("assistant", assistant)
    await cl.Message(content=WELCOME_MESSAGE, author="dlp_email_scanner_agent").send()


@cl.on_message
async def on_message(message: cl.Message):
    """Handle each user message using AG2 async single-agent execution."""
    assistant: ConversableAgent = cl.user_session.get("assistant")

    response = await assistant.a_run(
        message=message.content,
        clear_history=False,
        max_turns=2,
        summary_method="last_msg",
        user_input=False,
    )

    tool_inputs: dict[str, dict[str, str]] = {}

    async for event in response.events:
        if isinstance(event, ExecuteFunctionEvent):
            event_data = event.content
            tool_key = getattr(event_data, "call_id", None) or event_data.func_name
            tool_inputs[tool_key] = {
                "name": event_data.func_name,
                "input": _format_content(event_data.arguments) or "(no arguments)",
            }
            continue

        if not isinstance(event, ExecutedFunctionEvent):
            continue

        event_data = event.content
        tool_key = getattr(event_data, "call_id", None) or event_data.func_name
        step_data = tool_inputs.get(
            tool_key,
            {
                "name": event_data.func_name,
                "input": "(no arguments)",
            },
        )
        async with cl.Step(name=step_data["name"], type="tool") as step:
            step.input = step_data["input"]
            step.output = _format_content(event_data.content)

    summary = await response.summary
    final_text = _format_content(summary)
    await cl.Message(content=final_text).send()