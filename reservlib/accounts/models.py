from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    STUDENT = "student"
    STAFF = "staff"
    ROLE_CHOICES = [(STUDENT, "Öğrenci"), (STAFF, "Kütüphane görevlisi")]

    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default=STUDENT)
    student_number = models.CharField(max_length=20, unique=True, null=True, blank=True)
    email = models.EmailField(unique=True)

    @property
    def is_student(self):
        return self.role == self.STUDENT

    @property
    def is_library_staff(self):
        return self.role == self.STAFF
