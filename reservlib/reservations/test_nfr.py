"""NFR-1 (performans) ve NFR-2 (eşzamanlılık) ölçümleri. Çalıştırma:
   python manage.py test reservations.test_nfr -v 2
"""
import threading
import time
from datetime import datetime, timedelta

from django.db import close_old_connections
from django.test import Client, TestCase, TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from reservations import services
from reservations.models import Reservation, ReservationSlot
from rooms.models import Room


class ConcurrencyTest(TransactionTestCase):
    """NFR-2: aynı dilime eşzamanlı 2 istek, 50 tur; çakışan kayıt 0 olmalı."""

    def test_double_booking_never_happens(self):
        room = Room.objects.create(name="O1", capacity=4, code="1")
        users = [User.objects.create_user(f"u{i}", f"u{i}@x.com", "parola123", student_number=str(i))
                 for i in range(2)]
        now = datetime(2026, 12, 7, 7, 0)
        overlaps = 0
        for turn in range(50):
            day = (now + timedelta(days=turn % 7)).date()
            hour = 8 + turn // 7  # her turda farklı dilim
            barrier = threading.Barrier(2)

            def attempt(u):
                close_old_connections()
                barrier.wait()
                try:
                    services.create_reservation(u, room, day, hour, 1, now)
                except Exception:
                    pass  # reddedilen istek (kural ya da kilit) başarısız sayılır
                finally:
                    close_old_connections()

            ts = [threading.Thread(target=attempt, args=(u,)) for u in users]
            [t.start() for t in ts]
            [t.join() for t in ts]
            if ReservationSlot.objects.filter(room=room, date=day, hour=hour).count() > 1:
                overlaps += 1
        print(f"\nNFR-2: 50 tur, çakışan kayıt = {overlaps}")
        self.assertEqual(overlaps, 0)


class PerformanceTest(TestCase):
    """NFR-1: 50 rezervasyonlu veriyle iki işlem 20'şer kez; ortalama <= 500 ms."""

    def setUp(self):
        self.room = Room.objects.create(name="O1", capacity=4, code="1")
        self.u = User.objects.create_user("s", "s@x.com", "parola123", student_number="1")
        self.day = timezone.now().date() + timedelta(days=1)
        for i in range(50):
            other = User.objects.create_user(f"o{i}", f"o{i}@x.com", "parola123", student_number=f"9{i}")
            d = self.day + timedelta(days=i // 14)
            r = Reservation.objects.create(user=other, room=self.room, date=d, start_hour=8 + i % 14, duration=1)
            ReservationSlot.objects.create(reservation=r, room=self.room, date=d, hour=r.start_hour)
        self.client = Client()
        self.client.force_login(self.u)

    def avg_ms(self, fn, n=20):
        t = time.perf_counter()
        for _ in range(n):
            fn()
        return (time.perf_counter() - t) / n * 1000

    def test_free_slots_page(self):
        ms = self.avg_ms(lambda: self.client.get(
            reverse("room_detail", args=[self.room.pk]), {"date": self.day.isoformat()}))
        print(f"\nNFR-1 boş saatler sayfası: {ms:.1f} ms")
        self.assertLessEqual(ms, 500)

    def test_reservation_action(self):
        far = self.day + timedelta(days=5)
        def act():
            services.create_reservation(self.u, self.room, far, 20, 1, datetime.now())
            r = Reservation.objects.filter(user=self.u, date=far).first()
            if r:
                r.status = "cancelled"
                r.save()
                r.slots.all().delete()
        ms = self.avg_ms(act)
        print(f"\nNFR-1 rezervasyon işlemi: {ms:.1f} ms")
        self.assertLessEqual(ms, 500)
