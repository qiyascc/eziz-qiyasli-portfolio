import os

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify
from django.utils.translation import get_language
from django.utils.translation import gettext as _

from .images import shrink

AZ_MAP = str.maketrans("əöüğışçƏÖÜĞIŞÇİ", "eougiscEOUGISCI")
RU_MAP = str.maketrans({
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "e", "ж": "zh", "з": "z", "и": "i", "й": "y",
    "к": "k", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u", "ф": "f",
    "х": "h", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "sch", "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
})


def ascii_slug(text, fallback="item"):
    return slugify(text.translate(AZ_MAP).lower().translate(RU_MAP))[:160] or fallback


def unique_slug(model, text, field="slug", skip=None):
    base = ascii_slug(text)
    slug, n = base, 2
    while model.objects.filter(**{field: slug}).exclude(pk=skip).exists():
        slug, n = f"{base}-{n}", n + 1
    return slug


def named_upload(folder, filename, label):
    ext = os.path.splitext(filename)[1].lower() or ".jpg"
    return f"{folder}/{ascii_slug(label, 'foto')}{ext}"


def project_cover_path(instance, filename):
    return named_upload("projects", filename, f"{instance.title} elektrik isleri")


def project_image_path(instance, filename):
    label = instance.caption or f"{instance.project.title} elektrik ustasi"
    return named_upload(f"projects/{instance.project.slug}", filename, label)


def gallery_path(instance, filename):
    return named_upload("gallery", filename, instance.caption or "elektrik ustasi eziz qiyasli")


def article_cover_path(instance, filename):
    return named_upload("articles", filename, instance.title)


def other_language():
    lang = get_language()
    return lang if lang and lang != settings.LANGUAGE_CODE else None


class Tr:
    """Reads a field in the active language and falls back to the Azerbaijani original."""

    def __init__(self, obj):
        self.obj = obj

    def __getattr__(self, name):
        lang = other_language()
        if lang:
            value = getattr(self.obj, f"{name}_{lang}", "")
            if value:
                return value
        return getattr(self.obj, name)


class Localized:
    translated_by = None
    indexed_by = None

    @property
    def tr(self):
        return Tr(self)

    def own(self, name):
        """A field in the active language with no fallback, for text that must not leak across languages."""
        lang = other_language()
        return getattr(self, f"{name}_{lang}" if lang else name)

    def available_in(self, lang):
        """Text-only content is shown in another language only once it is translated."""
        if lang == settings.LANGUAGE_CODE or not self.translated_by:
            return True
        return bool(getattr(self, f"{self.translated_by}_{lang}", ""))

    def complete_in(self, lang):
        """A page that only falls back to the original text is kept out of search in that language."""
        if lang == settings.LANGUAGE_CODE or not self.indexed_by:
            return True
        return bool(getattr(self, f"{self.indexed_by}_{lang}", ""))

    @classmethod
    def in_language(cls, queryset):
        lang = other_language()
        if lang and cls.translated_by:
            return queryset.exclude(**{f"{cls.translated_by}_{lang}": ""})
        return queryset


class ImageMixin:
    image_fields = ()

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        for name in self.image_fields:
            field = getattr(self, name)
            if field:
                shrink(field.path)


class SeoFields(models.Model):
    meta_title = models.CharField(
        max_length=70, blank=True, help_text="Title shown in search results. Blank builds one automatically."
    )
    meta_description = models.CharField(
        max_length=170, blank=True, help_text="Text shown under the title in search results. Blank builds one."
    )
    meta_title_ru = models.CharField("meta title (Russian)", max_length=70, blank=True)
    meta_description_ru = models.CharField("meta description (Russian)", max_length=170, blank=True)

    class Meta:
        abstract = True


class SiteSettings(Localized, ImageMixin, models.Model):
    image_fields = ("portrait", "hero_image", "og_image")

    name = models.CharField(max_length=120, default="Əziz Qiyaslı")
    role = models.CharField(max_length=120, default="Elektrik ustası")
    tagline = models.CharField(
        max_length=200, default="Evdən obyektə qədər təhlükəsiz və səliqəli elektrik işləri."
    )
    about = models.TextField(blank=True, help_text="Shown on the home and about pages. Blank lines start new paragraphs.")
    portrait = models.ImageField(upload_to="site/", blank=True)
    hero_image = models.ImageField(upload_to="site/", blank=True)
    years_experience = models.PositiveIntegerField(null=True, blank=True)
    location = models.CharField(max_length=120, default="Azərbaycan")
    base_city = models.CharField(max_length=80, blank=True, help_text="City the business is based in, e.g. Bakı.")
    street_address = models.CharField(max_length=200, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    whatsapp = models.CharField(max_length=40, blank=True, help_text="Number with country code, e.g. +994501234567")
    email = models.EmailField(blank=True)
    working_hours = models.CharField(max_length=120, blank=True)
    available = models.BooleanField(default=True, help_text="Shows the 'taking new work' signal.")
    marquee = models.CharField(
        max_length=300,
        default="Elektrik montajı · Panel quraşdırılması · İşıqlandırma · Təmir · Smart ev",
        help_text="Words for the moving strip, separated by ·",
    )
    seo_title = models.CharField(max_length=70, blank=True, help_text="Home page title in search results.")
    meta_description = models.CharField(max_length=300, blank=True, help_text="Home page text in search results.")
    og_image = models.ImageField(upload_to="site/", blank=True, help_text="Image for link previews, 1200×630.")
    google_verification = models.CharField(max_length=120, blank=True, help_text="Google Search Console code.")
    bing_verification = models.CharField(max_length=120, blank=True)
    yandex_verification = models.CharField(max_length=120, blank=True)
    analytics_id = models.CharField(max_length=40, blank=True, help_text="Google Analytics ID, e.g. G-XXXXXXX.")

    name_ru = models.CharField("name (Russian)", max_length=120, default="Азиз Гияслы")
    role_ru = models.CharField("role (Russian)", max_length=120, default="Электрик")
    tagline_ru = models.CharField(
        "tagline (Russian)", max_length=200,
        default="Безопасные и аккуратные электромонтажные работы — от дома до объекта.",
    )
    about_ru = models.TextField("about (Russian)", blank=True)
    location_ru = models.CharField("location (Russian)", max_length=120, default="Азербайджан")
    working_hours_ru = models.CharField("working hours (Russian)", max_length=120, blank=True)
    marquee_ru = models.CharField(
        "marquee (Russian)", max_length=300,
        default="Электромонтаж · Сборка щитов · Освещение · Ремонт · Умный дом",
    )
    seo_title_ru = models.CharField("home page title (Russian)", max_length=70, blank=True)
    meta_description_ru = models.CharField("home page description (Russian)", max_length=300, blank=True)

    class Meta:
        verbose_name = "settings"
        verbose_name_plural = "settings"

    def __str__(self):
        return "Site settings"

    @classmethod
    def load(cls):
        obj, _created = cls.objects.get_or_create(pk=1)
        return obj

    @property
    def marquee_items(self):
        return [w.strip() for w in self.tr.marquee.split("·") if w.strip()]

    @property
    def about_paragraphs(self):
        return [p for p in self.own("about").split("\n\n") if p.strip()]

    @property
    def whatsapp_digits(self):
        return "".join(c for c in self.whatsapp if c.isdigit())

    @property
    def phone_link(self):
        return "".join(c for c in self.phone if c.isdigit() or c == "+")


class Service(Localized, SeoFields):
    indexed_by = "title"

    title = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    description = models.TextField(blank=True, help_text="Short text for cards.")
    body = models.TextField(
        blank=True, help_text="Full page text. Blank lines start paragraphs, '## ' starts a heading, '- ' a list item."
    )
    title_ru = models.CharField("title (Russian)", max_length=120, blank=True)
    slug_ru = models.SlugField(
        "slug (Russian)", max_length=140, blank=True, help_text="Address on the Russian site. Blank builds one."
    )
    description_ru = models.TextField("description (Russian)", blank=True)
    body_ru = models.TextField("body (Russian)", blank=True)
    order = models.PositiveIntegerField(default=0)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(Service, self.title)
        if self.title_ru and not self.slug_ru:
            self.slug_ru = unique_slug(Service, self.title_ru, "slug_ru", self.pk)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("service", args=[self.tr.slug])

    @property
    def label(self):
        return self.tr.title


class Area(Localized, SeoFields):
    indexed_by = "name"

    name = models.CharField(max_length=80, help_text="e.g. Bakı")
    slug = models.SlugField(unique=True, blank=True)
    locative = models.CharField(max_length=80, help_text="Form used in headings, e.g. Bakıda")
    intro = models.TextField(blank=True)
    body = models.TextField(
        blank=True, help_text="Blank lines start paragraphs, '## ' starts a heading, '- ' a list item."
    )
    districts = models.CharField(max_length=600, blank=True, help_text="Districts and settlements, comma separated.")
    name_ru = models.CharField("name (Russian)", max_length=80, blank=True, help_text="e.g. Баку")
    slug_ru = models.SlugField("slug (Russian)", blank=True, help_text="Address on the Russian site. Blank builds one.")
    locative_ru = models.CharField(
        "locative (Russian)", max_length=80, blank=True, help_text="Form used in headings, e.g. в Баку"
    )
    intro_ru = models.TextField("intro (Russian)", blank=True)
    body_ru = models.TextField("body (Russian)", blank=True)
    districts_ru = models.CharField("districts (Russian)", max_length=600, blank=True)
    published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(Area, self.name)
        if self.name_ru and not self.slug_ru:
            self.slug_ru = unique_slug(Area, self.name_ru, "slug_ru", self.pk)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("area", args=[self.tr.slug])

    @property
    def label(self):
        return self.tr.name

    @property
    def place(self):
        """Locative form for the active language; the plain name when it is not translated."""
        lang = other_language()
        if lang:
            return getattr(self, f"locative_{lang}") or f"— {self.tr.name}"
        return self.locative

    @property
    def heading(self):
        return _("%(place)s elektrik ustası") % {"place": self.place}

    @property
    def heading_lines(self):
        return _("%(place)s|elektrik ustası.") % {"place": self.place}

    @property
    def district_items(self):
        return [d.strip() for d in self.tr.districts.split(",") if d.strip()]


class Faq(Localized, models.Model):
    translated_by = "question"

    question = models.CharField(max_length=200)
    answer = models.TextField()
    question_ru = models.CharField("question (Russian)", max_length=200, blank=True)
    answer_ru = models.TextField("answer (Russian)", blank=True)
    area = models.ForeignKey(Area, null=True, blank=True, on_delete=models.CASCADE, related_name="faqs")
    service = models.ForeignKey(Service, null=True, blank=True, on_delete=models.CASCADE, related_name="faqs")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "question"

    def __str__(self):
        return self.question


class Category(Localized, models.Model):
    name = models.CharField(max_length=80)
    name_ru = models.CharField("name (Russian)", max_length=80, blank=True)
    slug = models.SlugField(unique=True, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(Category, self.name)
        super().save(*args, **kwargs)


class Published(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(published=True)


class Project(Localized, ImageMixin, SeoFields):
    image_fields = ("cover",)
    indexed_by = "title"

    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    category = models.ForeignKey(Category, null=True, blank=True, on_delete=models.SET_NULL, related_name="projects")
    city = models.CharField(max_length=80, blank=True, help_text="e.g. Bakı, Sumqayıt, Gəncə")
    client = models.CharField(max_length=120, blank=True)
    year = models.PositiveIntegerField(null=True, blank=True)
    duration = models.CharField(max_length=60, blank=True, help_text="e.g. 3 həftə")
    summary = models.CharField(max_length=240, blank=True, help_text="One line for lists and cards.")
    description = models.TextField(blank=True, help_text="Blank lines start new paragraphs.")
    scope = models.CharField(max_length=300, blank=True, help_text="Work done, comma separated.")
    title_ru = models.CharField("title (Russian)", max_length=160, blank=True)
    city_ru = models.CharField(
        "city (Russian)", max_length=80, blank=True, help_text="Blank uses the Russian name of the matching area."
    )
    duration_ru = models.CharField("duration (Russian)", max_length=60, blank=True)
    summary_ru = models.CharField("summary (Russian)", max_length=240, blank=True)
    description_ru = models.TextField("description (Russian)", blank=True)
    scope_ru = models.CharField("scope (Russian)", max_length=300, blank=True)
    cover = models.ImageField(upload_to=project_cover_path, blank=True)
    featured = models.BooleanField(default=False, help_text="Show on the home page.")
    published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    objects = models.Manager()
    live = Published()

    class Meta:
        ordering = ["order", "-year", "-created"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(Project, self.title)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("project", args=[self.slug])

    @property
    def label(self):
        return self.tr.title

    @property
    def place(self):
        lang = other_language()
        if not lang or not self.city:
            return self.city
        own = getattr(self, f"city_{lang}")
        if own:
            return own
        area = Area.objects.filter(name__iexact=self.city).first()
        return area.tr.name if area else self.city

    @property
    def scope_items(self):
        return [s.strip() for s in self.tr.scope.split(",") if s.strip()]

    @property
    def cover_image(self):
        if self.cover:
            return self.cover
        first = self.images.first()
        return first.image if first else None

    @property
    def alt(self):
        place = f", {self.place}" if self.city else ""
        return _("%(title)s — elektrik işləri") % {"title": f"{self.tr.title}{place}"}


class ProjectImage(Localized, ImageMixin, models.Model):
    image_fields = ("image",)

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to=project_image_path)
    caption = models.CharField(max_length=200, blank=True, help_text="Also used as the image description for search.")
    caption_ru = models.CharField("caption (Russian)", max_length=200, blank=True)
    in_gallery = models.BooleanField(default=True, help_text="Also show on the gallery page.")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.caption or f"{self.project} #{self.pk}"

    @property
    def alt(self):
        return f"{self.tr.caption} — {self.project.tr.title}" if self.caption else self.project.alt


class GalleryPhoto(Localized, ImageMixin, models.Model):
    image_fields = ("image",)

    image = models.ImageField(upload_to=gallery_path)
    caption = models.CharField(max_length=200, blank=True, help_text="Also used as the image description for search.")
    caption_ru = models.CharField("caption (Russian)", max_length=200, blank=True)
    published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "-created"]

    def __str__(self):
        return self.caption or f"Photo #{self.pk}"

    @property
    def alt(self):
        return self.tr.caption or _("Elektrik ustası Əziz Qiyaslı — iş prosesi")


class Article(Localized, ImageMixin, SeoFields):
    image_fields = ("cover",)
    translated_by = "title"

    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    summary = models.CharField(max_length=240, blank=True)
    body = models.TextField(help_text="Blank lines start paragraphs, '## ' starts a heading, '- ' a list item.")
    title_ru = models.CharField(
        "title (Russian)", max_length=160, blank=True, help_text="The article appears on the Russian site once this is filled."
    )
    slug_ru = models.SlugField(
        "slug (Russian)", max_length=180, blank=True, help_text="Address on the Russian site. Blank builds one."
    )
    summary_ru = models.CharField("summary (Russian)", max_length=240, blank=True)
    body_ru = models.TextField("body (Russian)", blank=True)
    cover = models.ImageField(upload_to=article_cover_path, blank=True)
    published = models.BooleanField(default=True)
    created = models.DateTimeField(default=timezone.now)
    updated = models.DateTimeField(auto_now=True)

    objects = models.Manager()
    live = Published()

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(Article, self.title)
        if self.title_ru and not self.slug_ru:
            self.slug_ru = unique_slug(Article, self.title_ru, "slug_ru", self.pk)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("article", args=[self.tr.slug])

    @property
    def label(self):
        return self.tr.title


class SocialLink(models.Model):
    PLATFORMS = [
        ("instagram", "Instagram"),
        ("facebook", "Facebook"),
        ("tiktok", "TikTok"),
        ("youtube", "YouTube"),
        ("whatsapp", "WhatsApp"),
        ("telegram", "Telegram"),
        ("linkedin", "LinkedIn"),
        ("other", "Other"),
    ]

    platform = models.CharField(max_length=20, choices=PLATFORMS)
    url = models.URLField()
    handle = models.CharField(max_length=80, blank=True, help_text="e.g. @eziz.elektrik")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.get_platform_display()


class Message(models.Model):
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=40)
    email = models.EmailField(blank=True)
    text = models.TextField()
    language = models.CharField(max_length=5, blank=True, help_text="Site language the message was sent from.")
    read = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return f"{self.name} · {self.phone}"
