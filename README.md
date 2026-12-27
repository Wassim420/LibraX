# LibraX

[![Tests](https://github.com/Wassim420/LibraX/actions/workflows/tests.yml/badge.svg)](https://github.com/Wassim420/LibraX/actions/workflows/tests.yml)

A library management system for multi-branch libraries, built with Django. Members
browse the catalog, borrow and reserve books, and pay fines. Staff manage loans,
stock and memberships, and administrators follow it all in reports.

![LibraX home page](docs/screenshots/home.png)

## Features

- **Catalog:** search, genre filters, sorting, authors, reviews and ratings
- **Rentals:** request, approval, renewal and return, with automatic late fines
- **Reservations:** a waiting list for books that are out
- **Memberships:** plans with their own rental, download and access limits
- **Branches:** stock per branch, copy tracking and transfer requests
- **Digital library:** search Open Library, Google Books and Project Gutenberg
- **Reports:** rentals, revenue, members and branches

Online payment is simulated, and the reader for uploaded e-books is still a placeholder.

| Catalog | My rentals | Admin dashboard |
| --- | --- | --- |
| ![Catalog](docs/screenshots/catalog.png) | ![My rentals](docs/screenshots/my-rentals.png) | ![Dashboard](docs/screenshots/dashboard.png) |

**Built with:** Python, Django 6, MySQL or SQLite, and plain HTML, CSS and JavaScript.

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

## Commands

Run these from `backend/`:

| Command | What it does |
| --- | --- |
| `python manage.py seed_demo` | Adds demo branches, plans and books without changing existing records |
| `python manage.py fetch_covers` | Downloads missing covers from Open Library |
| `python manage.py add_sample_ebooks` | Attaches placeholder e-books, for development only |
| `python manage.py update_overdue` | Marks late rentals as overdue and notifies members. Schedule it daily |

## Project structure

```text
LibraX/
├── .github/workflows/   Automatic tests
├── docs/screenshots/    Images used in this README
├── requirements.txt
└── backend/
    ├── manage.py
    ├── .env.example     Configuration template
    ├── backend/         Settings and main URLs
    ├── accounts/        Users, roles, login and profiles
    ├── catalog/         Books, authors and genres
    ├── inventory/       Physical copies
    ├── branches/        Branches and transfers
    ├── rentals/         Loans, renewals and returns
    ├── reservations/    Waiting list
    ├── memberships/     Plans and subscriptions
    ├── payments/        Payments, fines and invoices
    ├── elibrary/        LibraX's own e-books
    ├── digital/         Books from external APIs
    ├── reviews/         Ratings and moderation
    ├── notifications/   In-app messages
    ├── reports/         Admin dashboard
    ├── public/          Home and about pages
    ├── templates/       HTML pages
    ├── static/          CSS, icons and logo
    ├── media/           Uploaded files and covers
    └── tests/           Automated tests
```

## Roles

| Role | Can do |
| --- | --- |
| Member | Browse, request and renew rentals, reserve, review, pay fines |
| Librarian | Also manage books, copies, rentals, reservations, reviews and transfers |
| Library Admin | Also manage staff, branches, payments and reports |
| Super Admin | Also create branches and manage other super admins |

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
