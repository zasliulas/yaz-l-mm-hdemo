from django.contrib.auth import login
from django.shortcuts import redirect, render

from .forms import StudentSignupForm


def home(request):
    if not request.user.is_authenticated:
        return redirect("login")
    if request.user.is_library_staff:
        return redirect("staff_dashboard")
    return redirect("room_list")


def signup(request):
    form = StudentSignupForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        return redirect("home")
    return render(request, "accounts/signup.html", {"form": form})
