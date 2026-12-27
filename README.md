# LibraX

A library management system built with Django: book catalog, physical rentals,
reservations, fines, memberships, multiple branches and a digital library that
searches Open Library, Google Books and Project Gutenberg.

## Quick start

Requires Python 3.12 or newer.

```bash
git clone https://github.com/Wassim420/LibraX.git
cd LibraX
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cd backend
cp .env.example .env            # Windows: copy .env.example .env
```

Edit `.env`: set `DB_PASSWORD` for MySQL, or set `DB_ENGINE=sqlite` to run
without a database server. Then:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

A superuser starts with the *Member* role. Change it to *Super Admin* at
`/admin/` so the menus and redirects match.

`python seed.py` creates sample branches and membership plans. Run it on an empty
database only: **it deletes every existing branch, along with its copies and rentals.**

## Roles

| Role | Can do |
| --- | --- |
| Member | Browse, request and renew rentals, reserve, review, pay fines |
| Librarian | Also manage books, copies, rentals, reservations, reviews and transfers |
| Library Admin | Also manage staff, branches, payments and reports |
| Super Admin | Also create branches and manage other super admins |

## Daily job

Schedule this once a day (cron or Windows Task Scheduler). It marks late rentals
as overdue and notifies their members:

```bash
python manage.py update_overdue
```

## Tests

```bash
cd backend
DB_ENGINE=sqlite python manage.py test
```

In PowerShell, run `$env:DB_ENGINE="sqlite"` first.

## Production

Set `DJANGO_SETTINGS_MODULE=backend.settings.production`, plus `SECRET_KEY`,
`ALLOWED_HOSTS` and the `DB_*` variables. These settings require HTTPS. Have your
web server serve `/static/` (after `collectstatic`) and `/media/`.
