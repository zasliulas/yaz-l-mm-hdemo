# ReservLib (BIL403, Grup 10)
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python manage.py makemigrations accounts rooms reservations
python manage.py migrate
python manage.py createsuperuser     # sonra /admin'den kullanıcının role alanını "staff" yapın
python manage.py runserver
python manage.py test
```
Öğrenci kayıt ekranından açılır; görevli yalnızca createsuperuser/admin ile.
