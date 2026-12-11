from django.shortcuts import redirect, render

from .decorators import owner_required
from .models import User
from .staff_forms import StaffForm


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
