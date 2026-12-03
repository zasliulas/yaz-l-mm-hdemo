# Kabul testi tablosu (elle doldurulur)
"Otomatik test" sütunu kodda ilgili testi gösterir. "Elle sonuç" sütununu uygulamayı çalıştırıp siz doldurun.

| Hikaye | Kabul ölçütü | Otomatik test | Elle sonuç |
|---|---|---|---|
| US-1 | Ad, numara, e-posta, parolayla kayıt; parola ≥ 8 | test_views: test_signup_creates_student, test_short_password_rejected | |
| US-1 | Aynı e-posta/numarayla ikinci kayıt reddedilir | test_duplicate_email_and_number_rejected | |
| US-1 | Yanlış parola reddedilir; parola hash'li | test_signup_creates_student (hash) | Yanlış parola: |
| US-1 | 30 dk işlemsizlikte oturum kapanır | yok (ayar: SESSION_COOKIE_AGE=1800) | |
| US-2 | 7 güne kadar gün seçimi, boş/dolu dilimler | test_flow: test_reserve_then_slot_shown_taken | |
| US-2 | Kapalı odalar görünmez | test_inactive_room_hidden | |
| US-2 | Dolu dilimde kimlik gösterilmez | test_room_detail_does_not_reveal_user | |
| US-3 | 1–3 saatlik rezervasyon, onay mesajı | test_flow, test_nfr | Onay mesajı: |
| US-3 | Çakışma reddedilir, eşzamanlıda tek başarılı | test_conflict_rejected, ConcurrencyTest | |
| US-3 | 3 saat/gün ve 7 gün sınırı | test_daily_limit, test_max_7_days | |
| US-3 | Kısıtlıya engel, bitiş tarihi görünür | test_restriction_after_third_no_show | Bitiş tarihi ekranda: |
| US-4 | Yalnız kendi ve başlamamış rezervasyon iptali | test_cannot_cancel_others, test_other_student_cannot_cancel | |
| US-4 | İptal dilimi boşaltır, ceza yok | test_cancel_frees_slot_and_no_penalty | |
| US-5 | Check-in 15 dk içinde; dışında reddedilir | test_checkin_15_ok_16_rejected, test_checkin_too_early_rejected | |
| US-5 | Yanlış kod reddedilir; durum "Check-in yapıldı" | test_wrong_code | |
| US-6 | 15 dk sonra "Gelinmedi", oda boşalır | test_no_show_frees_slot | |
| US-6 | 30 günde 3 gelmeme → 7 gün kısıt | test_restriction_after_third_no_show | |
| US-7 | Oda ekle/düzenle; boş alan ve aynı ad reddedilir | test_room_requires_fields, test_duplicate_room_name_rejected | |
| US-7 | Öğrenciye 403 | test_student_gets_403 | |
| US-8 | "N odadan M'si dolu", kalan süre | yok | Elle: |
| US-8 | Gün seçip dilim/durum, kısıtlı öğrenciler | yok | Elle: |
| US-8 | Öğrenciye 403 | test_student_gets_403 | |
