# Əziz Qiyaslı — portfolio

Portfolio site for Əziz Qiyaslı, an electrician working across Azerbaijan. Built with Django; every piece of content is edited from the admin panel.

Live: https://eziz-qiyasli.ubermensch.cc

## Pages

- `/` home: hero with a working light switch and bulb, services, areas, numbers, featured projects, questions, articles
- `/xidmetler/` services, `/xidmetler/<slug>/` one page per service
- `/elektrik-ustasi/` service areas, `/elektrik-ustasi/<slug>/` one landing page per area (Bakı, Sumqayıt, Lökbatan to start)
- `/layiheler/` projects with category filter, `/layiheler/<slug>/` project detail with photos
- `/qalereya/` gallery with lightbox (standalone photos plus project photos)
- `/meslehetler/` advice articles, `/suallar/` questions and answers
- `/haqqinda/` about, `/sosial/` social links, `/elaqe/` contact details and a message form
- `/ru/` the same site in Russian, with its own addresses: `/ru/uslugi/`, `/ru/elektrik/baku/`, `/ru/proekty/`, `/ru/sovety/`, `/ru/kontakty/` and so on
- `/admin/` admin panel ([django-cc-admin](https://pypi.org/project/django-cc-admin/))

## Admin

- **Settings**: name, role, tagline, about text, portrait, phone, WhatsApp, email, hours, address, search engine fields
- **Projects**: title, category, city, client, year, summary, description, scope, cover and any number of photos
- **Gallery**: standalone photos
- **Services**, **Areas**, **Articles**, **Questions**: each service, area and article gets its own page
- **Categories**, **Social links**
- **Messages**: contact form submissions, with a badge for unread ones

Uploaded images are scaled down to 2200px on the long side and served as resized WebP copies.

## Languages

Azerbaijani is the main language; Russian lives under `/ru/`.

- Every model has a **Russian** section in the admin. Services, areas and projects fall back to the Azerbaijani text until they are translated, and such fallback pages are kept out of search (`noindex`, no sitemap entry). Articles and questions appear on the Russian site only once they are translated.
- Russian addresses are built from the Russian title (`Баку` becomes `/ru/elektrik/baku/`) and can be changed in the admin.
- Interface text is in `locale/ru/LC_MESSAGES/django.po`; message ids are the Azerbaijani originals. After editing it run `manage.py compilemessages -l ru` (needs GNU gettext). The compiled `.mo` file is committed, so servers do not need gettext.
- Page titles and descriptions for search are written per language in `portfolio/views.py`.
- Pages link to each other with `hreflang` tags and in the sitemap. The contact form records which language a message came from.

## Search engines

- Every page has its own title, description, canonical URL, Open Graph tags and one `h1`. Projects, services, areas and articles can override title and description in the admin.
- JSON-LD on every page: `Electrician`, `Person`, `WebSite` and `BreadcrumbList`, plus `Service`, `FAQPage`, `Article`, `ImageGallery`, `CreativeWork` or `ItemList` where they fit.
- `/sitemap.xml` (with images), `/robots.txt`, `/llms.txt` and a web manifest are generated from the database.
- Adding an area in the admin creates a new landing page such as `/elektrik-ustasi/gence/`.
- Search Console, Bing and Yandex verification codes and a Google Analytics ID go into Settings.
- `manage.py indexnow` sends every sitemap URL to IndexNow (Bing, Yandex). It needs `EQ_SITE_URL` and `EQ_INDEXNOW_KEY`.
- Fonts and scripts are served from the site itself; content is readable without JavaScript.

## Run locally

```
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py setup_site
.venv/bin/python manage.py createsuperuser
.venv/bin/python manage.py runserver
```

`setup_site` creates the settings record and the starter services, areas, questions and articles from `portfolio/content.py`, with their Russian text from `portfolio/content_ru.py`. It never overwrites what is already there.

## Production

Copy `.env.example` to `.env` and set:

- `EQ_DEBUG=0`
- `EQ_SECRET_KEY`
- `EQ_ALLOWED_HOSTS` and `EQ_CSRF_ORIGINS`, comma separated
- `EQ_SITE_URL` and `EQ_INDEXNOW_KEY` for the `indexnow` command
- `EQ_DB_PATH` and `EQ_MEDIA_ROOT` if the database and uploads live elsewhere

Then:

```
.venv/bin/python manage.py migrate
.venv/bin/python manage.py setup_site
.venv/bin/python manage.py collectstatic --noinput
```

`deploy/` holds the systemd unit (gunicorn on `127.0.0.1:8141`) and the nginx site, which serves `/static/` and `/media/` directly.

## Tests

```
.venv/bin/python manage.py test portfolio
```
