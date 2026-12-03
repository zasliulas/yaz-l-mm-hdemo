from django import forms

from .models import Room


class RoomForm(forms.ModelForm):
    class Meta:
        model = Room
        fields = ("name", "capacity", "code", "is_active")
        labels = {"name": "Oda adı", "capacity": "Kapasite", "code": "Check-in kodu", "is_active": "Aktif"}

    def clean_capacity(self):
        c = self.cleaned_data["capacity"]
        if c < 1:
            raise forms.ValidationError("Kapasite en az 1 olmalı.")
        return c
