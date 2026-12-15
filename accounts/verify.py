from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.core.mail import send_mail
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode


class VerifyTokenGenerator(PasswordResetTokenGenerator):
    key_salt = "accounts.verify_email"

    def _make_hash_value(self, user, timestamp):
        # Changes once verified or if the email changes, so a link works once.
        return f"{user.pk}{user.email}{user.email_verified}{timestamp}"


verify_token = VerifyTokenGenerator()


def send_verification(request, user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = verify_token.make_token(user)
    path = reverse("verify_email", kwargs={"uidb64": uid, "token": token})
    link = f"{request.scheme}://{request.get_host()}{path}"
    send_mail(
        "Verify your JejeDesk email",
        f"Confirm this email address for your JejeDesk account:\n\n{link}\n\n"
        "If you didn't create this account, ignore this email.",
        None,
        [user.email],
    )
