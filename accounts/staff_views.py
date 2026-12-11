from django.contrib.auth.forms import SetPasswordForm
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .decorators import owner_required
from .models import User
from .staff_forms import StaffForm


def _staff_member(request, pk):
    # Only staff of the owner's own business. Owners (including yourself) never match.
    return get_object_or_404(
        User, pk=pk, business=request.user.business, role=User.Role.STAFF
    )


@owner_required
def staff_list(request):
    members = User.objects.filter(business=request.user.business).order_by(
        "-role", "-is_active", "first_name"
    )
    return render(request, "staff/staff_list.html", {"members": members})


@owner_required
def staff_add(request):
    if request.method == "POST":
        form = StaffForm(request.POST)
        if form.is_valid():
            form.save(request.user.business)
            return redirect("staff_list")
    else:
        form = StaffForm()
    return render(request, "staff/staff_add.html", {"form": form})


@owner_required
@require_POST
def staff_toggle(request, pk):
    member = _staff_member(request, pk)
    member.is_active = not member.is_active
    member.save(update_fields=["is_active"])
    return redirect("staff_list")


@owner_required
def staff_password(request, pk):
    member = _staff_member(request, pk)
    if request.method == "POST":
        form = SetPasswordForm(member, request.POST)
        if form.is_valid():
            form.save()
            return redirect("staff_list")
    else:
        form = SetPasswordForm(member)
    return render(
        request, "staff/staff_password.html", {"form": form, "member": member}
    )
