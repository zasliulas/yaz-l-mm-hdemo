"""İş kuralları: saf fonksiyonlar. `now` hep parametre, testte saat sabitlenir."""
from datetime import date, datetime, timedelta

OPEN_HOUR = 8
CLOSE_HOUR = 22            # son dilim 21.00-22.00
MAX_DURATION = 3
MAX_DAILY_HOURS = 3
MAX_DAYS_AHEAD = 7
CHECKIN_WINDOW = timedelta(minutes=15)
NO_SHOW_LIMIT = 3
NO_SHOW_PERIOD = timedelta(days=30)
BAN_PERIOD = timedelta(days=7)


def start_of(day: date, hour: int) -> datetime:
    return datetime(day.year, day.month, day.day, hour)


def validate_slot(day: date, start_hour: int, duration: int, now: datetime):
    """Hata mesajı döndürür, sorun yoksa None."""
    if duration not in (1, 2, 3):
        return "Süre 1, 2 veya 3 saat olmalı."
    if start_hour < OPEN_HOUR or start_hour + duration > CLOSE_HOUR:
        return "Saatler 08.00-22.00 arasında olmalı."
    if start_of(day, start_hour) < now.replace(minute=0, second=0, microsecond=0):
        return "Geçmiş bir dilim seçilemez."
    if day > now.date() + timedelta(days=MAX_DAYS_AHEAD):
        return "En fazla 7 gün sonrası için rezervasyon yapılabilir."
    return None


def exceeds_daily_limit(existing_hours: int, duration: int) -> bool:
    return existing_hours + duration > MAX_DAILY_HOURS


def is_no_show(status: str, start: datetime, now: datetime) -> bool:
    return status == "pending" and now > start + CHECKIN_WINDOW


def can_check_in(status: str, start: datetime, now: datetime) -> bool:
    """Başlangıçtan sonraki ilk 15 dk (15. dakika dahil)."""
    return status == "pending" and start <= now <= start + CHECKIN_WINDOW


def can_cancel(status: str, start: datetime, now: datetime) -> bool:
    return status == "pending" and now < start


def restricted_until(no_show_starts, now: datetime):
    """Son 30 günde >=3 gelmeme varsa, 3. gelmemeden (güncel olan) 7 gün sonrası; yoksa None.
    NOT: 7 günün başlangıcı P2'de net değilse ekipçe teyit edin."""
    recent = sorted(s for s in no_show_starts if now - s <= NO_SHOW_PERIOD)
    if len(recent) < NO_SHOW_LIMIT:
        return None
    until = recent[-1] + CHECKIN_WINDOW + BAN_PERIOD
    return until if until > now else None
