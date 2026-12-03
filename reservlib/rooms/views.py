from datetime import date, timedelta

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.decorators import staff_required
from reservations import rules
from reservations.models import ReservationSlot
from reservations.services import expire_no_shows

from .forms import RoomForm
from .models import Room


def _login(view):
    from django.contrib.auth.decorators import login_required
    return login_required(view)


@_login
def room_list(request):
    expire_no_shows(timezone.now())
    return render(request, "rooms/list.html", {"rooms": Room.objects.filter(is_active=True)})


@_login
def room_detail(request, pk):
    now = timezone.now()
    expire_no_shows(now)
    room = get_object_or_404(Room, pk=pk, is_active=True)
    try:
        day = date.fromisoformat(request.GET.get("date", ""))
    except ValueError:
        day = now.date()
    day = max(now.date(), min(day, now.date() + timedelta(days=rules.MAX_DAYS_AHEAD)))
    taken = set(ReservationSlot.objects.filter(room=room, date=day).values_list("hour", flat=True))
    hours = []
    for h in range(rules.OPEN_HOUR, rules.CLOSE_HOUR):
        past = rules.start_of(day, h) < now.replace(minute=0, second=0, microsecond=0)
        hours.append({"hour": h, "end": h + 1, "taken": h in taken, "past": past})
    days = [now.date() + timedelta(days=i) for i in range(rules.MAX_DAYS_AHEAD + 1)]
    return render(request, "rooms/detail.html", {
        "room": room, "day": day, "hours": hours, "days": days,
        "can_reserve": request.user.is_student})


# --- Görevli: oda yönetimi (US-7) ---
@staff_required
def manage_list(request):
    return render(request, "rooms/manage_list.html", {"rooms": Room.objects.all()})


@staff_required
def manage_form(request, pk=None):
    room = get_object_or_404(Room, pk=pk) if pk else None
    form = RoomForm(request.POST or None, instance=room)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Oda kaydedildi.")
        return redirect("room_manage")
    return render(request, "rooms/manage_form.html", {"form": form, "room": room})


@staff_required
@require_POST
def manage_delete(request, pk):
    room = get_object_or_404(Room, pk=pk)
    if room.reservations.exists():
        messages.error(request, "Rezervasyonu olan oda silinemez; pasife alın.")
    else:
        room.delete()
        messages.success(request, "Oda silindi.")
    return redirect("room_manage")
