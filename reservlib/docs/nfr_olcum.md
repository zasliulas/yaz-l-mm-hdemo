# Kalite ölçümleri (sonuçları gerçek çıktıyla doldurun)
| ID | Nasıl çalıştırılır | Hedef | Ölçülen |
|---|---|---|---|
| NFR-1 | `python manage.py test reservations.test_nfr.PerformanceTest -v 2` | ≤ 500 ms | |
| NFR-2 | `python manage.py test reservations.test_nfr.ConcurrencyTest -v 2` | 0 çakışma | |
| NFR-3 | `python manage.py test reservations.test_views.AccessControlTest` | %100 ret | |
| NFR-4 | 5 kişiyle telefonda elle; süre tutulur | 4/5 < 2 dk | |
| NFR-5 | `flake8` ve `coverage run manage.py test && coverage report` | 0 uyarı; ≥ %60 | |

Not: NFR-2 SQLite'ta dosya kilidi nedeniyle bazı isteklerin "database is locked" ile reddedilmesi mümkündür; bu çakışma değil, reddedilen istektir. Raporda bunu belirtin.
