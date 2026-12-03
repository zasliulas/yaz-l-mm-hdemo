from datetime import date, timedelta

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.decorators import staff_required, student_required
from accounts.models import User
from rooms.models import Room

from . import services
from .models import Reservation
from .services import ReservationError


@student_required
@require_POST
def reserve(request):
    room = get_object_or_404(Room, pk=request.POST.get("room"))
    try:
        day = date.fromisoformat(request.POST.get("date", ""))
        start = int(request.POST.get("start_hour", ""))
        duration = int(request.POST.get("duration", ""))
    except ValueError:
        messages.error(request, "Geçersiz tarih veya saat.")
        return redirect("room_detail", pk=room.pk)
    try:
        services.create_reservation(request.user, room, day, start, duration, timezone.now())
        messages.success(request, "Rezervasyon oluşturuldu.")
        return redirect("my_reservations")
    except ReservationError as e:
        messages.error(request, str(e))
        return redirect(f"/rooms/{room.pk}/?date={day.isoformat()}")


@student_required
def my_reservations(request):
    now = timezone.now()
    services.expire_no_shows(now)
    items = Reservation.objects.filter(user=request.user).select_related("room").order_by("-date", "-start_hour")
    since = now - timedelta(days=30)
    no_shows = Reservation.objects.filter(user=request.user, status=Reservation.NO_SHOW, date__gte=since.date()).count()
    until = services.restriction_end(request.user, now)
    rows = [{"r": r, "can_cancel": r.status == "pending" and now < r.start_datetime(),
             "can_checkin": r.status == "pending" and r.start_datetime() <= now}
            for r in items]
    return render(request, "reservations/my.html", {"rows": rows, "no_shows": no_shows, "until": until})


@student_required
@require_POST
def cancel(request, pk):
    res = get_object_or_404(Reservation, pk=pk)  # sahiplik services içinde denetlenir (403)
    try:
        services.cancel_reservation(request.user, res, timezone.now())
        messages.success(request, "Rezervasyon iptal edildi.")
    except ReservationError as e:
        messages.error(request, str(e))
    return redirect("my_reservations")


@student_required
@require_POST
def checkin(request, pk):
    res = get_object_or_404(Reservation, pk=pk)
    try:
        services.check_in(request.user, res, request.POST.get("code", "").strip(), timezone.now())
        messages.success(request, "Check-in yapıldı.")
    except ReservationError as e:
        messages.error(request, str(e))
    return redirect("my_reservations")


@staff_required
def dashboard(request):
    now = timezone.now()
    services.expire_no_shows(now)
    try:
        day = date.fromisoformat(request.GET.get("date", ""))
    except ValueError:
        day = now.date()
    rooms = list(Room.objects.filter(is_active=True))
    busy = {}
    for r in Reservation.objects.filter(
            date=now.date(), status__in=["pending", "checked_in"]).select_related("room", "user"):
        if r.start_datetime() <= now < r.end_datetime():
            left = int((r.end_datetime() - now).total_seconds() // 60)
            busy[r.room_id] = {"r": r, "left": left}
    status = [{"room": rm, "cur": busy.get(rm.id)} for rm in rooms]
    day_rows = [{"room": rm, "items": Reservation.objects.filter(room=rm, date=day).select_related("user")
                 .order_by("start_hour")} for rm in rooms]
    no_shows = Reservation.objects.filter(
        status=Reservation.NO_SHOW, date__gte=(now - timedelta(days=30)).date()
    ).select_related("room", "user").order_by("-date", "-start_hour")
    restricted = []
    for u in User.objects.filter(role=User.STUDENT, reservations__status=Reservation.NO_SHOW).distinct():
        until = services.restriction_end(u, now)
        if until:
            restricted.append({"user": u, "until": until})
    return render(request, "reservations/dashboard.html", {
        "status": status, "busy_count": len(busy), "room_count": len(rooms), "day": day,
        "day_rows": day_rows, "no_shows": no_shows, "restricted": restricted})
