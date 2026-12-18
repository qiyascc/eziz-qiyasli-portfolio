from django.db import models
from django.urls import reverse
from django.utils.text import slugify

from .images import shrink


class ImageMixin:
    image_fields = ()

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        for name in self.image_fields:
            field = getattr(self, name)
            if field:
                shrink(field.path)


class SiteSettings(ImageMixin, models.Model):
    image_fields = ("portrait", "hero_image")

    name = models.CharField(max_length=120, default="Əziz Qiyaslı")
    role = models.CharField(max_length=120, default="Elektrik ustası")
    tagline = models.CharField(
        max_length=200, default="Evdən obyektə qədər təhlükəsiz və səliqəli elektrik işləri."
    )
    about = models.TextField(blank=True, help_text="Shown on the home page. Blank lines start new paragraphs.")
    portrait = models.ImageField(upload_to="site/", blank=True)
    hero_image = models.ImageField(upload_to="site/", blank=True)
    years_experience = models.PositiveIntegerField(default=10)
    location = models.CharField(max_length=120, default="Azərbaycan")
    phone = models.CharField(max_length=40, blank=True)
    whatsapp = models.CharField(max_length=40, blank=True, help_text="Number with country code, e.g. +994501234567")
    email = models.EmailField(blank=True)
    working_hours = models.CharField(max_length=120, blank=True, default="Hər gün 09:00 – 20:00")
    available = models.BooleanField(default=True, help_text="Shows the 'taking new work' signal.")
    marquee = models.CharField(
        max_length=300,
        default="Elektrik montajı · Panel quraşdırılması · İşıqlandırma · Təmir · Smart ev",
        help_text="Words for the moving strip, separated by ·",
    )
    meta_description = models.CharField(max_length=300, blank=True)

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


class Service(models.Model):
    title = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title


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


class PublishedProjects(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(published=True)


class Project(ImageMixin, models.Model):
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
    cover = models.ImageField(upload_to="projects/", blank=True)
    featured = models.BooleanField(default=False, help_text="Show on the home page.")
    published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    created = models.DateTimeField(auto_now_add=True)

    objects = models.Manager()
    live = PublishedProjects()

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
    def cover_url(self):
        if self.cover:
            return self.cover.url
        first = self.images.first()
        return first.image.url if first else ""


class ProjectImage(ImageMixin, models.Model):
    image_fields = ("image",)

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="projects/")
    caption = models.CharField(max_length=200, blank=True)
    in_gallery = models.BooleanField(default=True, help_text="Also show on the gallery page.")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.caption or f"{self.project} #{self.pk}"


class GalleryPhoto(ImageMixin, models.Model):
    image_fields = ("image",)

    image = models.ImageField(upload_to="gallery/")
    caption = models.CharField(max_length=200, blank=True)
    published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "-created"]

    def __str__(self):
        return self.caption or f"Photo #{self.pk}"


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


AZ_MAP = str.maketrans("əöüğışçƏÖÜĞIŞÇİ", "eougiscEOUGISCI")


def unique_slug(model, text):
    base = slugify(text.translate(AZ_MAP))[:160] or "item"
    slug, n = base, 2
    while model.objects.filter(slug=slug).exists():
        slug, n = f"{base}-{n}", n + 1
    return slug
