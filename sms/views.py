from django.shortcuts import render

from .models import SMSMessage


def home(request):
    """Message log page: shows recorded sends plus sent/failed counts."""
    context = {
        "history": SMSMessage.objects.all()[:20],
        "sent_count": SMSMessage.objects.filter(status=SMSMessage.Status.SENT).count(),
        "failed_count": SMSMessage.objects.filter(status=SMSMessage.Status.FAILED).count(),
    }
    return render(request, "sms/home.html", context)
