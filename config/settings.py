import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def env_list(name, default=""):
    return [v.strip() for v in os.environ.get(name, default).split(",") if v.strip()]


SECRET_KEY = os.environ.get("EQ_SECRET_KEY", "dev-only-change-me")
DEBUG = os.environ.get("EQ_DEBUG", "1") == "1"
ALLOWED_HOSTS = env_list("EQ_ALLOWED_HOSTS", "localhost,127.0.0.1")
CSRF_TRUSTED_ORIGINS = env_list("EQ_CSRF_ORIGINS")

INSTALLED_APPS = [
    "cc_admin",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "portfolio",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "portfolio.context.site",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": os.environ.get("EQ_DB_PATH", BASE_DIR / "db.sqlite3"),
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
]

LANGUAGE_CODE = "az"
LANGUAGES = [("az", "Azərbaycanca"), ("ru", "Русский")]
LOCALE_PATHS = [BASE_DIR / "locale"]
TIME_ZONE = "Asia/Baku"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = Path(os.environ.get("EQ_MEDIA_ROOT", BASE_DIR / "media"))
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        if DEBUG
        else "whitenoise.storage.CompressedManifestStaticFilesStorage"
    },
}

DATA_UPLOAD_MAX_NUMBER_FILES = 200
FILE_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

SITE_URL = os.environ.get("EQ_SITE_URL", "")
INDEXNOW_KEY = os.environ.get("EQ_INDEXNOW_KEY", "")

CC_ADMIN = {
    "SITE_HEADER": "Əziz Qiyaslı",
    "SITE_SUBHEADER": "Portfolio admin",
    "SITE_TITLE": "Əziz Qiyaslı admin",
    "SITE_URL": "/",
    "SITE_SYMBOL": "zap",
    "THEME": "midnight",
    "SIDEBAR": {
        "navigation": [
            {
                "title": "Inbox",
                "items": [
                    {
                        "title": "Messages",
                        "icon": "mail",
                        "link": "admin:portfolio_message_changelist",
                        "badge": "portfolio.dashboard.new_messages",
                        "badge_variant": "warning",
                    },
                ],
            },
            {
                "title": "Portfolio",
                "items": [
                    {"title": "Projects", "icon": "briefcase", "link": "admin:portfolio_project_changelist"},
                    {"title": "Categories", "icon": "tags", "link": "admin:portfolio_category_changelist"},
                    {"title": "Gallery", "icon": "images", "link": "admin:portfolio_galleryphoto_changelist"},
                ],
            },
            {
                "title": "Search pages",
                "items": [
                    {"title": "Services", "icon": "wrench", "link": "admin:portfolio_service_changelist"},
                    {"title": "Areas", "icon": "map-pin", "link": "admin:portfolio_area_changelist"},
                    {"title": "Articles", "icon": "book-open", "link": "admin:portfolio_article_changelist"},
                    {"title": "Questions", "icon": "message-circle", "link": "admin:portfolio_faq_changelist"},
                ],
            },
            {
                "title": "Site",
                "items": [
                    {"title": "Settings", "icon": "settings", "link": "admin:portfolio_sitesettings_changelist"},
                    {"title": "Social links", "icon": "share-2", "link": "admin:portfolio_sociallink_changelist"},
                    {"title": "Users", "icon": "users", "link": "admin:auth_user_changelist"},
                ],
            },
        ],
    },
}

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
