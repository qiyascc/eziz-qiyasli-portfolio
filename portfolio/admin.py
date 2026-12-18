from django.contrib import admin
from django.utils.html import format_html

from .models import (
    Area, Article, Category, Faq, GalleryPhoto, Message, Project, ProjectImage, Service, SiteSettings, SocialLink,
)

SEO = ("Search engines", {
    "fields": ["meta_title", "meta_description", "meta_title_ru", "meta_description_ru"], "classes": ["collapse"],
})


def russian(*fields):
    return ("Russian", {
        "fields": [f"{name}_ru" for name in fields],
        "description": "Text for the Russian site (/ru/). Empty fields fall back to the Azerbaijani text.",
    })


def thumb(image, size=64):
    if not image:
        return "—"
    return format_html(
        '<img src="{}" style="width:{}px;height:{}px;object-fit:cover;border-radius:6px">', image.url, size, size
    )


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = [
        ("Identity", {"fields": ["name", "role", "tagline", "about", "years_experience", "location"]}),
        ("Images", {"fields": ["portrait", "hero_image"]}),
        ("Contact", {"fields": ["phone", "whatsapp", "email", "working_hours", "available"]}),
        ("Address", {"fields": ["base_city", "street_address", "latitude", "longitude"]}),
        ("Page", {"fields": ["marquee"]}),
        russian("name", "role", "tagline", "about", "location", "working_hours", "marquee", "seo_title",
                "meta_description"),
        ("Search engines", {"fields": [
            "seo_title", "meta_description", "og_image",
            "google_verification", "bing_verification", "yandex_verification", "analytics_id",
        ]}),
    ]

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        from django.shortcuts import redirect

        return redirect("admin:portfolio_sitesettings_change", SiteSettings.load().pk)


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ["title", "slug", "order"]
    list_editable = ["order"]
    prepopulated_fields = {"slug": ["title"]}
    fieldsets = [
        (None, {"fields": ["title", "slug", "description", "body", "order"]}),
        russian("title", "slug", "description", "body"),
        SEO,
    ]


@admin.register(Area)
class AreaAdmin(admin.ModelAdmin):
    list_display = ["name", "locative", "slug", "published", "order"]
    list_editable = ["published", "order"]
    prepopulated_fields = {"slug": ["name"]}
    fieldsets = [
        (None, {"fields": ["name", "locative", "slug", "intro", "body", "districts", "published", "order"]}),
        russian("name", "locative", "slug", "intro", "body", "districts"),
        SEO,
    ]


@admin.register(Faq)
class FaqAdmin(admin.ModelAdmin):
    list_display = ["question", "area", "service", "order"]
    list_editable = ["order"]
    list_filter = ["area", "service"]
    search_fields = ["question", "answer", "question_ru", "answer_ru"]
    fieldsets = [
        (None, {"fields": ["question", "answer", "area", "service", "order"]}),
        ("Russian", {
            "fields": ["question_ru", "answer_ru"],
            "description": "The question appears on the Russian site once it is translated.",
        }),
    ]


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ["title", "published", "created"]
    list_editable = ["published"]
    search_fields = ["title", "summary", "body"]
    prepopulated_fields = {"slug": ["title"]}
    fieldsets = [
        (None, {"fields": ["title", "slug", "summary", "body", "cover", "published", "created"]}),
        ("Russian", {
            "fields": ["title_ru", "slug_ru", "summary_ru", "body_ru"],
            "description": "The article appears on the Russian site once it has a Russian title.",
        }),
        SEO,
    ]


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "name_ru", "slug", "order", "project_count"]
    list_editable = ["order"]
    fields = ["name", "name_ru", "slug", "order"]
    prepopulated_fields = {"slug": ["name"]}

    @admin.display(description="Projects")
    def project_count(self, obj):
        return obj.projects.count()


class ProjectImageInline(admin.TabularInline):
    model = ProjectImage
    extra = 3
    fields = ["preview", "image", "caption", "caption_ru", "in_gallery", "order"]
    readonly_fields = ["preview"]

    @admin.display(description="")
    def preview(self, obj):
        return thumb(obj.image)


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ["cover_thumb", "title", "category", "city", "year", "featured", "published", "order"]
    list_display_links = ["cover_thumb", "title"]
    list_editable = ["featured", "published", "order"]
    list_filter = ["category", "city", "featured", "published", "year"]
    search_fields = ["title", "city", "client", "summary", "description"]
    prepopulated_fields = {"slug": ["title"]}
    inlines = [ProjectImageInline]
    fieldsets = [
        (None, {"fields": ["title", "slug", "category", "summary", "description", "scope"]}),
        ("Details", {"fields": ["city", "client", "year", "duration"]}),
        ("Cover", {"fields": ["cover"]}),
        ("Visibility", {"fields": ["featured", "published", "order"]}),
        russian("title", "city", "summary", "description", "scope", "duration"),
        SEO,
    ]

    @admin.display(description="")
    def cover_thumb(self, obj):
        return thumb(obj.cover_image, 48)


@admin.register(GalleryPhoto)
class GalleryPhotoAdmin(admin.ModelAdmin):
    list_display = ["preview", "caption", "published", "order", "created"]
    list_display_links = ["preview", "caption"]
    list_editable = ["published", "order"]
    fields = ["image", "caption", "caption_ru", "published", "order"]

    @admin.display(description="")
    def preview(self, obj):
        return thumb(obj.image, 56)


@admin.register(SocialLink)
class SocialLinkAdmin(admin.ModelAdmin):
    list_display = ["platform", "handle", "url", "order"]
    list_editable = ["order"]


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ["name", "phone", "email", "short_text", "language", "read", "created"]
    list_filter = ["read", "language"]
    list_editable = ["read"]
    search_fields = ["name", "phone", "email", "text"]
    readonly_fields = ["name", "phone", "email", "text", "language", "created"]
    actions = ["mark_read"]

    def has_add_permission(self, request):
        return False

    @admin.display(description="Message")
    def short_text(self, obj):
        return obj.text[:80]

    @admin.action(description="Mark as read")
    def mark_read(self, request, queryset):
        queryset.update(read=True)

    def change_view(self, request, object_id, form_url="", extra_context=None):
        Message.objects.filter(pk=object_id, read=False).update(read=True)
        return super().change_view(request, object_id, form_url, extra_context)
