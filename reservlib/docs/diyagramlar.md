# Diyagramlar (Mermaid; GitHub'da doğrudan görünür)

## Sınıf diyagramı
```mermaid
classDiagram
  class User { role; student_number; email }
  class Room { name; capacity; code; is_active }
  class Reservation { date; start_hour; duration; status; checked_in_at }
  class ReservationSlot { date; hour }
  User "1" --> "*" Reservation
  Room "1" --> "*" Reservation
  Reservation "1" --> "*" ReservationSlot
  Room "1" --> "*" ReservationSlot
  note for ReservationSlot "UniqueConstraint(room, date, hour)"
```

## Sıralama: rezervasyon yapma
```mermaid
sequenceDiagram
  Ogrenci->>View: POST /reservations/reserve/
  View->>Services: create_reservation()
  Services->>Services: expire_no_shows(now)
  Services->>Rules: validate_slot, restriction, günlük limit
  Services->>DB: atomic: Reservation + ReservationSlot
  alt dilim dolu
    DB-->>Services: IntegrityError
    Services-->>View: ReservationError
  else
    Services-->>View: Reservation
  end
  View-->>Ogrenci: mesaj + yönlendirme
```

## Sıralama: check-in ve gelinmedi
```mermaid
sequenceDiagram
  Ogrenci->>View: POST /reservations/{id}/checkin/ (kod)
  View->>Services: check_in(user, res, kod, now)
  Services->>Services: expire_no_shows(now)
  Services->>Rules: can_check_in (0–15 dk)
  alt pencere dışı / yanlış kod
    Services-->>View: ReservationError
  else
    Services->>DB: status = checked_in
  end
```

## Mimari
```mermaid
flowchart LR
  Tarayici --> Views --> Services --> Rules
  Services --> Models --> SQLite[(SQLite)]
  Views --> Templates
  Views -. rol denetimi .-> Decorators
```
Not: "Sistem saati" aktörü kodda zamanlayıcı değildir; kural her istekte `expire_no_shows(now)` ile hesaplanır (R2).
