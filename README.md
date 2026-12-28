# <img src="static/icons/siusada.png" width="26" height="26" alt=""> SIUSADA

SIUSADA is a simple marketplace for Micro, Small and Medium Enterprises (MSME), run by Nusa Penida's local community.


This application was created to complete my undergraduate degree in Information Systems at STIKOM Bali (2021).

## Features

**Customers**

- Browse products and search by name, category and village
- Chat with a vendor on WhatsApp
- Add to cart and check out one vendor at a time
- Pay by manual transfer and upload the receipt
- See order history and status, and edit their profile

**Vendors**

- Dashboard with items sold, earnings, products and orders
- Create, update and delete their own products
- Review orders and payment receipts, then confirm them

**Admins**

- Manage users, categories, villages and orders at `/admin/`

Accounts sign in with email, which must be verified. New orders and confirmations are sent by email.

## Tech stack

| Layer | Used |
| --- | --- |
| Language | Python 3.14 |
| Framework | Django 5.2 LTS, django-allauth, django-crispy-forms, django-filter |
| Database | PostgreSQL 18 (psycopg 3) |
| Front end | Django templates, Bootstrap 5.3.9, jQuery 4.1.0, Bootstrap Icons 1.13.2 |
| Serving | Gunicorn, WhiteNoise |
| Tooling | [uv](https://docs.astral.sh/uv/), [Ruff](https://docs.astral.sh/ruff/), [ty](https://docs.astral.sh/ty/), Docker Compose, Make |

## Getting started

You need [Docker](https://docs.docker.com/get-docker/) with Compose, and Make.

```bash
make seed   # first time: create the database and demo data
make up     # start at http://localhost:8000
```

Demo accounts, all with the password `siusada-demo-123`:

| Role | Email |
| --- | --- |
| Customer | `customer@example.com` |
| Vendor | `vendor@example.com` |
| Admin | `admin@example.com` |

Emails are printed to the app log (`make logs`) unless `EMAIL` and `EPASS` are set.

If port 8000 is busy, run `WEB_PORT=8001 make up`.

## Commands

| Command | What it does |
| --- | --- |
| `make up` / `make start` | Start the app in the foreground / background |
| `make down` | Stop the containers, keeping the database |
| `make build` | Rebuild the images |
| `make logs` | Follow the app logs |
| `make shell` / `make dbshell` | Django shell / PostgreSQL shell |
| `make migrations` / `make migrate` | Create / apply database migrations |
| `make superuser` | Create an admin user |
| `make seed` | Load the demo data |
| `make test` | Run the tests |
| `make lint` / `make format` | Check / fix code style with Ruff |
| `make typecheck` | Type check with ty |
| `make css` | Rebuild Bootstrap from `frontend/siusada.scss` |
| `make check` | Lint, type check and test |
| `make lock` / `make upgrade` | Refresh / upgrade `uv.lock` (needs uv installed) |
| `make reset-db` | **Delete** the local database |

## Project structure

```text
core/       home page, customer profile, contact form, demo data command, tests
shop/       products, cart, checkout and payment
staff/      vendor dashboard
frontend/   Sass source for the Bootstrap build
userbase/   custom user model, sign-up and account forms
ecom/       settings and URLs
templates/  HTML templates
static/     CSS, JavaScript, fonts and images
```

## Configuration

Local development needs no configuration. All settings come from environment variables, which can be
put in a `.env` file; see [.env.example](.env.example).

| Variable | Purpose | Default |
| --- | --- | --- |
| `SECRET_KEY` | Django secret key | required (Compose sets a development one) |
| `DEBUG` | Development mode | `False` (Compose sets `True`) |
| `ALLOWED_HOSTS` | Comma-separated host names | `localhost,127.0.0.1,[::1]` |
| `POSTGRESDB`, `POSTGRESUSER`, `POSTGRESPASS` | Database credentials | `siusada`, `siusada`, empty |
| `POSTGRESHOST`, `POSTGRESPORT` | Database address | `localhost`, `5432` |
| `HTTPS` | Secure cookies, HTTPS redirect and HSTS | `False` |
| `CSRF_TRUSTED_ORIGINS` | Trusted origins behind a proxy | empty |
| `EMAIL`, `EPASS` | Gmail address and app password | empty (print to console) |

## Deploying

```bash
docker build --target prod -t siusada .
```

Set `SECRET_KEY`, `ALLOWED_HOSTS`, the database variables and `HTTPS=True`, then run
`python manage.py migrate` once in the container before serving traffic.

Static files are served by WhiteNoise. **Uploaded media is not served** when `DEBUG` is off: serve
`/media/` from a web server or object storage, keep it on persistent storage, and restrict access to
`/media/payment_receipt/`.

## Known limitations

- The payment account numbers on the payment page are placeholders.
