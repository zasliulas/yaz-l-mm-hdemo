from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from rooms.models import Room

STAFF_URLS = ["staff_dashboard", "room_manage", "room_create"]


class AccessControlTest(TestCase):
    """NFR-3: görevli sayfaları öğrenciye ve girişsize kapalı."""

    def setUp(self):
        self.student = User.objects.create_user("s", "s@x.com", "parola123", student_number="1")
        self.staff = User.objects.create_user("g", "g@x.com", "parola123", role="staff")
        self.room = Room.objects.create(name="O1", capacity=4, code="1111")

    def urls(self):
        return [reverse(n) for n in STAFF_URLS] + [
            reverse("room_edit", args=[self.room.pk])]

    def test_student_gets_403(self):
        self.client.force_login(self.student)
        for url in self.urls():
            self.assertEqual(self.client.get(url).status_code, 403, url)

    def test_anonymous_redirected_to_login(self):
        for url in self.urls():
            r = self.client.get(url)
            self.assertEqual(r.status_code, 302, url)
            self.assertIn("/accounts/login/", r["Location"])

    def test_staff_ok_and_cannot_reserve(self):
        self.client.force_login(self.staff)
        for url in self.urls():
            self.assertEqual(self.client.get(url).status_code, 200, url)
        r = self.client.post(reverse("reserve"), {"room": self.room.pk})
        self.assertEqual(r.status_code, 403)


class AccountAndRoomTest(TestCase):
    def signup(self, **kw):
        data = {"first_name": "Ali", "username": "ali", "email": "ali@x.com", "student_number": "42",
                "password1": "guclu-parola-9", "password2": "guclu-parola-9"}
        data.update(kw)
        return self.client.post(reverse("signup"), data)

    def test_signup_creates_student(self):
        self.assertEqual(self.signup().status_code, 302)
        u = User.objects.get(username="ali")
        self.assertEqual(u.role, "student")
        self.assertNotEqual(u.password, "guclu-parola-9")  # hash

    def test_signup_cannot_make_staff(self):
        self.signup(role="staff")
        self.assertEqual(User.objects.get(username="ali").role, "student")

    def test_duplicate_email_and_number_rejected(self):
        self.signup()
        self.client.logout()
        self.signup(username="b", student_number="43")  # aynı e-posta
        self.signup(username="c", email="c@x.com")      # aynı numara
        self.assertEqual(User.objects.count(), 1)

    def test_short_password_rejected(self):
        self.signup(password1="abc12", password2="abc12")
        self.assertEqual(User.objects.count(), 0)

    def test_duplicate_room_name_rejected(self):
        User.objects.create_user("g", "g@x.com", "parola123", role="staff")
        self.client.login(username="g", password="parola123")
        self.client.post(reverse("room_create"), {"name": "A", "capacity": 4, "code": "1", "is_active": "on"})
        self.client.post(reverse("room_create"), {"name": "A", "capacity": 5, "code": "2", "is_active": "on"})
        self.assertEqual(Room.objects.filter(name="A").count(), 1)

    def test_room_requires_fields(self):
        User.objects.create_user("g", "g@x.com", "parola123", role="staff")
        self.client.login(username="g", password="parola123")
        self.client.post(reverse("room_create"), {"name": "", "capacity": "", "code": ""})
        self.assertEqual(Room.objects.count(), 0)
