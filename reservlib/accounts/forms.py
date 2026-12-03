from django.contrib.auth.forms import UserCreationForm

from .models import User


class StudentSignupForm(UserCreationForm):
    """Yalnızca öğrenci açar; rol sunucuda sabitlenir, görevli buradan açılamaz."""

    class Meta:
        model = User
        fields = ("first_name", "username", "email", "student_number")
        labels = {"first_name": "Ad", "username": "Kullanıcı adı",
                  "email": "E-posta", "student_number": "Öğrenci numarası"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("first_name", "email", "student_number"):
            self.fields[name].required = True

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.STUDENT
        if commit:
            user.save()
        return user
