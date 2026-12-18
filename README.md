# Əziz Qiyaslı — portfolio

Portfolio site for Əziz Qiyaslı, an electrician working across Azerbaijan. Built with Django; every piece of content is edited from the admin panel.

Live: https://eziz-qiyasli.ubermensch.cc

## Pages

- `/` home: hero with a working light switch and bulb, services, numbers, featured projects, photo strip
- `/layiheler/` projects with category filter, `/layiheler/<slug>/` project detail with photos
- `/qalereya/` gallery with lightbox (standalone photos plus project photos)
- `/sosial/` social media links
- `/elaqe/` contact details and a message form
- `/admin/` admin panel ([django-cc-admin](https://pypi.org/project/django-cc-admin/))

## Admin

- **Settings**: name, role, tagline, about text, portrait, hero image, phone, WhatsApp, email, hours, marquee words
- **Projects**: title, category, city, client, year, duration, summary, description, scope, cover and any number of photos
- **Gallery**: standalone photos
- **Services**, **Categories**, **Social links**
- **Messages**: contact form submissions, with a badge for unread ones

Uploaded images are scaled down to 2200px on the long side.

## Run locally

```
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py setup_site
.venv/bin/python manage.py createsuperuser
.venv/bin/python manage.py runserver
```

`setup_site` creates the settings record and starter services and categories.

## Production

Copy `.env.example` to `.env` and set:

- `EQ_DEBUG=0`
- `EQ_SECRET_KEY`
- `EQ_ALLOWED_HOSTS` and `EQ_CSRF_ORIGINS`, comma separated
- `EQ_DB_PATH` and `EQ_MEDIA_ROOT` if the database and uploads live elsewhere

Then:

```
.venv/bin/python manage.py migrate
.venv/bin/python manage.py collectstatic --noinput
```

`deploy/` holds the systemd unit (gunicorn on `127.0.0.1:8141`) and the nginx site, which serves `/static/` and `/media/` directly.

## Tests

```
.venv/bin/python manage.py test portfolio
```
