from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils.http import urlsafe_base64_decode
from django.views.decorators.http import require_POST

from .models import User
from .verify import send_verification, verify_token


def verify_email(request, uidb64, token):
    try:
        user = User.objects.get(pk=urlsafe_base64_decode(uidb64).decode())
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None
    ok = user is not None and verify_token.check_token(user, token)
    if ok:
        user.email_verified = True
        user.save(update_fields=["email_verified"])
    return render(request, "accounts/verify_result.html", {"ok": ok})


@login_required
@require_POST
def verify_resend(request):
    if not request.user.email_verified:
        send_verification(request, request.user)
    return render(request, "accounts/verify_sent.html")
