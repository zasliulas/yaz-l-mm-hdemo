# Eklenecekler
1. `django-admin startproject config .` + `startapp` ile 3 uygulama oluştur; bu klasördeki dosyaları üzerine kopyala.
2. config/settings.py:
```python
INSTALLED_APPS += ["accounts", "rooms", "reservations"]
AUTH_USER_MODEL = "accounts.User"   # İLK migrate'ten ÖNCE
TIME_ZONE = "Europe/Istanbul"
USE_TZ = False                      # kurallar yerel (naive) saatle çalışır
SESSION_COOKIE_AGE = 1800
SESSION_SAVE_EVERY_REQUEST = True
```
3. `python manage.py makemigrations accounts rooms reservations && python manage.py migrate && python manage.py test`
