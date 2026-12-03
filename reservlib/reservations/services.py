from datetime import datetime

from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.db.models import Sum

from . import rules
from .models import Reservation, ReservationSlot


class ReservationError(Exception):
    """Kullanıcıya gösterilebilir iş kuralı hatası."""


def expire_no_shows(now: datetime):
    """Zamanlayıcı yok (R2): oda listesi/görevli ekranı açılırken çağrılır."""
    for r in Reservation.objects.filter(status=Reservation.PENDING):
        if rules.is_no_show(r.status, r.start_datetime(), now):
            with transaction.atomic():
                r.status = Reservation.NO_SHOW
                r.save(update_fields=["status"])
                r.slots.all().delete()


def restriction_end(user, now: datetime):
    starts = [r.start_datetime() for r in
              Reservation.objects.filter(user=user, status=Reservation.NO_SHOW)]
    return rules.restricted_until(starts, now)


def create_reservation(user, room, day, start_hour, duration, now: datetime):
    if not user.is_student:
        raise PermissionDenied
    expire_no_shows(now)
    if not room.is_active:
        raise ReservationError("Oda kullanıma kapalı.")
    err = rules.validate_slot(day, start_hour, duration, now)
    if err:
        raise ReservationError(err)
    until = restriction_end(user, now)
    if until:
        raise ReservationError(
            f"Son 30 günde 3 kez gelmediğiniz için {until:%d.%m.%Y %H:%M} "
            "tarihine kadar rezervasyon yapamazsınız.")
    used = (Reservation.objects.filter(user=user, date=day,
            status__in=[Reservation.PENDING, Reservation.CHECKED_IN])
            .aggregate(t=Sum("duration"))["t"] or 0)
    if rules.exceeds_daily_limit(used, duration):
        raise ReservationError("Günlük toplam rezervasyon süresi en fazla 3 saat.")
    try:
        with transaction.atomic():
            res = Reservation.objects.create(user=user, room=room, date=day,
                                             start_hour=start_hour, duration=duration)
            ReservationSlot.objects.bulk_create([
                ReservationSlot(reservation=res, room=room, date=day, hour=h)
                for h in range(start_hour, start_hour + duration)])
    except IntegrityError:
        raise ReservationError("Bu oda ve saat dilimi dolu.")
    return res


def cancel_reservation(user, res: Reservation, now: datetime):
    if res.user_id != user.id:
        raise PermissionDenied
    if not rules.can_cancel(res.status, res.start_datetime(), now):
        raise ReservationError("Yalnızca başlamamış rezervasyon iptal edilebilir.")
    with transaction.atomic():
        res.status = Reservation.CANCELLED
        res.save(update_fields=["status"])
        res.slots.all().delete()
    return res


def check_in(user, res: Reservation, code: str, now: datetime):
    if res.user_id != user.id or not user.is_student:
        raise PermissionDenied
    expire_no_shows(now)
    res.refresh_from_db()
    if not rules.can_check_in(res.status, res.start_datetime(), now):
        raise ReservationError("Check-in yalnızca başlangıçtan sonraki ilk 15 dakikada yapılabilir.")
    if code != res.room.code:
        raise ReservationError("Oda kodu yanlış.")
    res.status = Reservation.CHECKED_IN
    res.checked_in_at = now
    res.save(update_fields=["status", "checked_in_at"])
    return res
