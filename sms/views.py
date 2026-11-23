from django.contrib import messages
from django.shortcuts import redirect, render

from .feedback import (
    DispatchStatus,
    SMSDispatchResult,
    normalize_provider_result,
    push_sms_feedback,
)
from .forms import SMSForm
from .models import SMSMessage


def _dispatch_sms(recipient: str, body: str) -> SMSDispatchResult:
    try:
        from . import services  # type: ignore[attr-defined]
    except ImportError:
        return SMSDispatchResult(
            status=DispatchStatus.UNCONFIGURED,
            recipient=recipient,
        )

    send_fn = getattr(services, "send_sms", None)
    if not callable(send_fn):
        return SMSDispatchResult(
            status=DispatchStatus.UNCONFIGURED,
            recipient=recipient,
        )

    try:
        raw_result = send_fn(recipient, body)
    except (ConnectionError, TimeoutError, OSError):
        return SMSDispatchResult(
            status=DispatchStatus.CONNECTION_ERROR,
            recipient=recipient,
        )
    except Exception:
        # Never expose raw provider exceptions or credentials to the UI.
        return SMSDispatchResult(
            status=DispatchStatus.PROVIDER_ERROR,
            recipient=recipient,
        )

    return normalize_provider_result(raw_result, recipient=recipient)


def home(request):
    if request.method == "POST":
        form = SMSForm(request.POST)
        if form.is_valid():
            recipient = form.cleaned_data["recipient"]
            body = form.cleaned_data["body"]
            result = _dispatch_sms(recipient, body)
            push_sms_feedback(request, result)
            return redirect("home")

        messages.warning(
            request,
            "Please fix the highlighted errors below before sending your SMS.",
        )
    else:
        form = SMSForm()

    context = {
        "form": form,
        "history": SMSMessage.objects.all()[:20],
        "sent_count": SMSMessage.objects.filter(status=SMSMessage.Status.SENT).count(),
        "failed_count": SMSMessage.objects.filter(status=SMSMessage.Status.FAILED).count(),
    }
    return render(request, "sms/home.html", context)
