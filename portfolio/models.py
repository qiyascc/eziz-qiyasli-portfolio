import os

from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

from .images import shrink

AZ_MAP = str.maketrans("əöüğışçƏÖÜĞIŞÇİ", "eougiscEOUGISCI")


def ascii_slug(text, fallback="item"):
    return slugify(text.translate(AZ_MAP))[:160] or fallback


def unique_slug(model, text):
    base = ascii_slug(text)
    slug, n = base, 2
    while model.objects.filter(slug=slug).exists():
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

    class Meta:
        abstract = True


class SiteSettings(ImageMixin, models.Model):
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

    class Meta:
        verbose_name = "settings"
        verbose_name_plural = "settings"

    def __str__(self):
        return "Site settings"

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    @property
    def marquee_items(self):
        return [w.strip() for w in self.marquee.split("·") if w.strip()]

    @property
    def whatsapp_digits(self):
        return "".join(c for c in self.whatsapp if c.isdigit())

    @property
    def phone_link(self):
        return "".join(c for c in self.phone if c.isdigit() or c == "+")


class Service(SeoFields):
    title = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    description = models.TextField(blank=True, help_text="Short text for cards.")
    body = models.TextField(
        blank=True, help_text="Full page text. Blank lines start paragraphs, '## ' starts a heading, '- ' a list item."
    )
    order = models.PositiveIntegerField(default=0)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(Service, self.title)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("service", args=[self.slug])


class Area(SeoFields):
    name = models.CharField(max_length=80, help_text="e.g. Bakı")
    slug = models.SlugField(unique=True, blank=True)
    locative = models.CharField(max_length=80, help_text="Form used in headings, e.g. Bakıda")
    intro = models.TextField(blank=True)
    body = models.TextField(
        blank=True, help_text="Blank lines start paragraphs, '## ' starts a heading, '- ' a list item."
    )
    districts = models.CharField(max_length=600, blank=True, help_text="Districts and settlements, comma separated.")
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
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("area", args=[self.slug])

    @property
    def district_items(self):
        return [d.strip() for d in self.districts.split(",") if d.strip()]


class Faq(models.Model):
    question = models.CharField(max_length=200)
    answer = models.TextField()
    area = models.ForeignKey(Area, null=True, blank=True, on_delete=models.CASCADE, related_name="faqs")
    service = models.ForeignKey(Service, null=True, blank=True, on_delete=models.CASCADE, related_name="faqs")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "question"

    def __str__(self):
        return self.question


class Category(models.Model):
    name = models.CharField(max_length=80)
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


class Project(ImageMixin, SeoFields):
    image_fields = ("cover",)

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
    def scope_items(self):
        return [s.strip() for s in self.scope.split(",") if s.strip()]

    @property
    def cover_image(self):
        if self.cover:
            return self.cover
        first = self.images.first()
        return first.image if first else None

    @property
    def alt(self):
        place = f", {self.city}" if self.city else ""
        return f"{self.title}{place} — elektrik işləri"


class ProjectImage(ImageMixin, models.Model):
    image_fields = ("image",)

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to=project_image_path)
    caption = models.CharField(max_length=200, blank=True, help_text="Also used as the image description for search.")
    in_gallery = models.BooleanField(default=True, help_text="Also show on the gallery page.")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.caption or f"{self.project} #{self.pk}"

    @property
    def alt(self):
        return f"{self.caption} — {self.project.title}" if self.caption else self.project.alt


class GalleryPhoto(ImageMixin, models.Model):
    image_fields = ("image",)

    image = models.ImageField(upload_to=gallery_path)
    caption = models.CharField(max_length=200, blank=True, help_text="Also used as the image description for search.")
    published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "-created"]

    def __str__(self):
        return self.caption or f"Photo #{self.pk}"

    @property
    def alt(self):
        return self.caption or "Elektrik ustası Əziz Qiyaslı — iş prosesi"


class Article(ImageMixin, SeoFields):
    image_fields = ("cover",)

    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    summary = models.CharField(max_length=240, blank=True)
    body = models.TextField(help_text="Blank lines start paragraphs, '## ' starts a heading, '- ' a list item.")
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
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("article", args=[self.slug])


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
    read = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return f"{self.name} · {self.phone}"
