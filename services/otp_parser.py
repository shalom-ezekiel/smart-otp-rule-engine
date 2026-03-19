from __future__ import annotations

import re

# ---------------------------------------------------------------------------
# Service keyword map: keyword fragments → canonical service name
# ---------------------------------------------------------------------------
_SERVICE_KEYWORDS: list[tuple[str, str]] = [
    ("bank", "Banking"),
    ("pay", "Payment"),
    ("wallet", "Wallet"),
    ("auth", "Authentication"),
    ("login", "Login"),
    ("verify", "Verification"),
    ("otp", "OTP Service"),
    ("secure", "Security"),
    ("amazon", "Amazon"),
    ("google", "Google"),
    ("apple", "Apple"),
    ("netflix", "Netflix"),
    ("uber", "Uber"),
    ("twitter", "Twitter"),
    ("facebook", "Facebook"),
    ("instagram", "Instagram"),
    ("whatsapp", "WhatsApp"),
]

# OTP pattern: 4–8 consecutive digits, word-bounded
_OTP_PATTERN = re.compile(r"\b(\d{4,8})\b")


def extract_otp(message: str) -> str | None:
    """Return the first 4-8 digit sequence found in the message, or None."""
    match = _OTP_PATTERN.search(message)
    return match.group(1) if match else None


def extract_service(message: str, sender: str) -> str | None:
    """
    Detect the service name from the message text and sender string.
    Returns the first matched canonical service name or None.
    """
    haystack = (message + " " + sender).lower()
    for keyword, service_name in _SERVICE_KEYWORDS:
        if keyword in haystack:
            return service_name
    return None
