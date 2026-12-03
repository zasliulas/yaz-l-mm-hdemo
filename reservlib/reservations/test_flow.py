from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from reservations.models import Reservation
from rooms.models import Room


class StudentFlowTest(TestCase):
    """Uçtan uca: rezervasyon, iptal, check-in, boş saatler sayfası (US-2..US-5)."""

    def setUp(self):
        self.u = User.objects.create_user("s", "s@x.com", "parola123", student_number="1")
        self.room = Room.objects.create(name="O1", capacity=4, code="1111")
        self.client.force_login(self.u)
        # gelecekteki bir gün seç: testin saate bağımlı olmaması için yarın
        self.day = timezone.now().date() + timedelta(days=1)

    def reserve(self, hour=10, dur=1):
        return self.client.post(reverse("reserve"), {
            "room": self.room.pk, "date": self.day.isoformat(), "start_hour": hour, "duration": dur})

    def test_reserve_then_slot_shown_taken(self):
        self.reserve(10, 2)
        self.assertEqual(Reservation.objects.count(), 1)
        page = self.client.get(reverse("room_detail", args=[self.room.pk]), {"date": self.day.isoformat()})
        self.assertContains(page, "Dolu")

    def test_cancel_own_reservation_frees_slot(self):
        self.reserve(10)
        r = Reservation.objects.get()
        self.client.post(reverse("cancel", args=[r.pk]))
        r.refresh_from_db()
        self.assertEqual(r.status, "cancelled")
        self.assertFalse(r.slots.exists())

    def test_other_student_cannot_cancel(self):
        self.reserve(10)
        r = Reservation.objects.get()
        User.objects.create_user("o", "o@x.com", "parola123", student_number="2")
        self.client.logout()
        self.client.login(username="o", password="parola123")
        self.assertEqual(self.client.post(reverse("cancel", args=[r.pk])).status_code, 403)

    def test_checkin_too_early_rejected(self):
        self.reserve(10)
        r = Reservation.objects.get()
        self.client.post(reverse("checkin", args=[r.pk]), {"code": "1111"})
        r.refresh_from_db()
        self.assertEqual(r.status, "pending")

    def test_inactive_room_hidden(self):
        Room.objects.create(name="Kapalı", capacity=2, code="9", is_active=False)
        self.assertNotContains(self.client.get(reverse("room_list")), "Kapalı")

    def test_room_detail_does_not_reveal_user(self):
        self.reserve(10)
        page = self.client.get(reverse("room_detail", args=[self.room.pk]), {"date": self.day.isoformat()})
        self.assertNotContains(page, "s@x.com")
