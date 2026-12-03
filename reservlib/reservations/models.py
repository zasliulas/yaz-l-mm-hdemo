from django.conf import settings
from django.db import models

from . import rules


class Reservation(models.Model):
    PENDING, CHECKED_IN, NO_SHOW, CANCELLED = "pending", "checked_in", "no_show", "cancelled"
    STATUS_CHOICES = [
        (PENDING, "Bekliyor"), (CHECKED_IN, "Check-in yapıldı"),
        (NO_SHOW, "Gelinmedi"), (CANCELLED, "İptal"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reservations")
    room = models.ForeignKey("rooms.Room", on_delete=models.CASCADE, related_name="reservations")
    date = models.DateField()
    start_hour = models.PositiveSmallIntegerField()
    duration = models.PositiveSmallIntegerField()
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default=PENDING)
    checked_in_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def start_datetime(self):
        return rules.start_of(self.date, self.start_hour)

    def end_datetime(self):
        return rules.start_of(self.date, self.start_hour + self.duration)


class ReservationSlot(models.Model):
    """Çakışmayı veritabanı engeller: (room, date, hour) benzersiz."""
    reservation = models.ForeignKey(Reservation, on_delete=models.CASCADE, related_name="slots")
    room = models.ForeignKey("rooms.Room", on_delete=models.CASCADE)
    date = models.DateField()
    hour = models.PositiveSmallIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["room", "date", "hour"], name="uniq_room_slot"),
        ]
