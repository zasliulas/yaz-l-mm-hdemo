from datetime import date, datetime, timedelta

from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.test import RequestFactory, TestCase

from accounts.decorators import staff_required
from accounts.models import User
from reservations import services
from reservations.models import Reservation
from reservations.services import ReservationError
from rooms.models import Room

DAY = date(2026, 12, 7)
NOW = datetime(2026, 12, 7, 7, 0)


class ReservationRulesTest(TestCase):
    def setUp(self):
        self.u1 = User.objects.create_user("a", "a@x.com", "parola123", student_number="1")
        self.u2 = User.objects.create_user("b", "b@x.com", "parola123", student_number="2")
        self.room = Room.objects.create(name="Oda 1", capacity=6, code="4321")

    def book(self, user=None, hour=10, dur=1, day=DAY, now=NOW):
        return services.create_reservation(user or self.u1, self.room, day, hour, dur, now)

    def test_conflict_rejected(self):
        self.book(hour=10, dur=2)
        with self.assertRaises(ReservationError):
            self.book(user=self.u2, hour=11)

    def test_daily_limit(self):
        self.book(hour=9, dur=3)
        with self.assertRaises(ReservationError):
            self.book(hour=14)

    def test_max_7_days(self):
        with self.assertRaises(ReservationError):
            self.book(day=NOW.date() + timedelta(days=8))

    def test_checkin_15_ok_16_rejected(self):
        r = self.book(hour=10)
        start = r.start_datetime()
        services.check_in(self.u1, r, "4321", start + timedelta(minutes=15))
        r2 = self.book(user=self.u2, hour=12)
        with self.assertRaises(ReservationError):
            services.check_in(self.u2, r2, "4321", r2.start_datetime() + timedelta(minutes=16))

    def test_wrong_code(self):
        r = self.book(hour=10)
        with self.assertRaises(ReservationError):
            services.check_in(self.u1, r, "0000", r.start_datetime())

    def test_no_show_frees_slot(self):
        r = self.book(hour=10)
        services.expire_no_shows(r.start_datetime() + timedelta(minutes=16))
        r.refresh_from_db()
        self.assertEqual(r.status, Reservation.NO_SHOW)
        self.book(user=self.u2, hour=10, now=r.start_datetime() + timedelta(minutes=16))

    def test_restriction_after_third_no_show(self):
        last = None
        for i in range(3):
            d = DAY + timedelta(days=i)
            r = self.book(day=d, hour=10, now=datetime(d.year, d.month, d.day, 7))
            last = r.start_datetime() + timedelta(minutes=16)
            services.expire_no_shows(last)
        with self.assertRaises(ReservationError):
            services.create_reservation(self.u1, self.room, DAY + timedelta(days=4), 10, 1, last)

    def test_cannot_cancel_others(self):
        r = self.book(hour=10)
        with self.assertRaises(PermissionDenied):
            services.cancel_reservation(self.u2, r, NOW)

    def test_cancel_frees_slot_and_no_penalty(self):
        r = self.book(hour=10)
        services.cancel_reservation(self.u1, r, NOW)
        self.assertEqual(services.restriction_end(self.u1, NOW), None)
        self.book(user=self.u2, hour=10)

    def test_student_gets_403_on_staff_view(self):
        view = staff_required(lambda request: HttpResponse("ok"))
        req = RequestFactory().get("/")
        req.user = self.u1
        with self.assertRaises(PermissionDenied):
            view(req)
