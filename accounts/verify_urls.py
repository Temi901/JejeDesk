from django.urls import path

from . import verify_views

urlpatterns = [
    path("verify/resend/", verify_views.verify_resend, name="verify_resend"),
    path("verify/<uidb64>/<token>/", verify_views.verify_email, name="verify_email"),
]
