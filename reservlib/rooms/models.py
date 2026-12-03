from django.db import models


class Room(models.Model):
    name = models.CharField(max_length=60, unique=True)
    capacity = models.PositiveIntegerField()
    code = models.CharField(max_length=10, help_text="Kapıdaki check-in kodu")
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name
