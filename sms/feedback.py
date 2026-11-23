"""User feedback helpers for SMS submission outcomes (Member 2).

Maps backend and SMS provider outcomes to clear, non-technical Django messages
without exposing sensitive credentials, API tokens, or raw stack traces.
"""

from dataclasses import dataclass
from typing import Any

from django.contrib import messages


class DispatchStatus:
    """Standardized outcome categories between backend/provider and UI feedback."""

    SUBMITTED = "submitted"
    INVALID_CREDENTIALS = "invalid_credentials"
    CONNECTION_ERROR = "connection_error"
    REJECTED = "rejected"
    UNCONFIGURED = "unconfigured"
    PROVIDER_ERROR = "provider_error"


@dataclass(frozen=True)
class SMSDispatchResult:
    """Structured result returned by the SMS sending hook."""

    status: str
    recipient: str = ""
    provider_sid: str = ""
    delivery_verified: bool = False


def normalize_provider_result(raw_result: Any, recipient: str) -> SMSDispatchResult:
    """
    Convert a backend/provider return value into an SMSDispatchResult.

    Supports either an SMSDispatchResult instance or a plain dictionary from
    Member 3's SMS service, such as:
        {"ok": True, "provider_sid": "SM..."}
        {"ok": False, "error_type": "invalid_credentials"}
    """
    if isinstance(raw_result, SMSDispatchResult):
        return raw_result

    if isinstance(raw_result, dict):
        if raw_result.get("ok"):
            return SMSDispatchResult(
                status=DispatchStatus.SUBMITTED,
                recipient=recipient,
                provider_sid=str(raw_result.get("provider_sid", "")),
                delivery_verified=bool(raw_result.get("delivery_verified", False)),
            )

        error_type = str(raw_result.get("error_type", "")).lower().strip()
        if error_type in {"credentials", "invalid_credentials", "auth", "authentication"}:
            mapped = DispatchStatus.INVALID_CREDENTIALS
        elif error_type in {"network", "connection", "connection_error", "timeout"}:
            mapped = DispatchStatus.CONNECTION_ERROR
        elif error_type in {"rejected", "invalid_recipient", "unverified"}:
            mapped = DispatchStatus.REJECTED
        elif error_type in {"unconfigured", "not_configured"}:
            mapped = DispatchStatus.UNCONFIGURED
        else:
            mapped = DispatchStatus.PROVIDER_ERROR

        return SMSDispatchResult(status=mapped, recipient=recipient)

    return SMSDispatchResult(status=DispatchStatus.PROVIDER_ERROR, recipient=recipient)


def build_feedback_message(result: SMSDispatchResult) -> tuple[int, str]:
    """
    Return a (django.contrib.messages level, user-friendly text) pair for a result.

    Important: Never claims "SMS delivered" unless delivery_verified is True.
    """
    recipient_label = result.recipient or "the recipient"

    if result.status == DispatchStatus.SUBMITTED:
        if result.delivery_verified:
            return (
                messages.SUCCESS,
                f"SMS to {recipient_label} has been confirmed as delivered.",
            )
        return (
            messages.SUCCESS,
            f"SMS successfully submitted to the provider for {recipient_label}. "
            "Delivery depends on the recipient's mobile carrier.",
        )

    if result.status == DispatchStatus.INVALID_CREDENTIALS:
        return (
            messages.ERROR,
            "Unable to send SMS because the SMS provider credentials are missing or invalid. "
            "Please check the server environment configuration.",
        )

    if result.status == DispatchStatus.CONNECTION_ERROR:
        return (
            messages.ERROR,
            "Could not connect to the SMS provider right now. "
            "Please check your internet connection and try again.",
        )

    if result.status == DispatchStatus.REJECTED:
        return (
            messages.ERROR,
            f"The SMS request for {recipient_label} was rejected by the provider. "
            "Verify the phone number and ensure it is authorized for your provider account.",
        )

    if result.status == DispatchStatus.UNCONFIGURED:
        return (
            messages.WARNING,
            "Your input passed validation, but the SMS provider integration is not "
            "configured yet. No SMS was sent.",
        )

    return (
        messages.ERROR,
        "The SMS request could not be completed due to a provider error. "
        "Please try again later.",
    )


def push_sms_feedback(request, result: SMSDispatchResult) -> None:
    """Attach the appropriate Django notification message to the current request."""
    level, text = build_feedback_message(result)
    messages.add_message(request, level, text)
