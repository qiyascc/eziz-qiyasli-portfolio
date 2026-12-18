from django.contrib import admin
from django.utils.html import format_html

from .models import Category, GalleryPhoto, Message, Project, ProjectImage, Service, SiteSettings, SocialLink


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
        ("Page", {"fields": ["marquee", "meta_description"]}),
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
    list_display = ["title", "order"]
    list_editable = ["order"]


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "order", "project_count"]
    list_editable = ["order"]
    prepopulated_fields = {"slug": ["name"]}

    @admin.display(description="Projects")
    def project_count(self, obj):
        return obj.projects.count()


class ProjectImageInline(admin.TabularInline):
    model = ProjectImage
    extra = 3
    fields = ["preview", "image", "caption", "in_gallery", "order"]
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
    ]

    @admin.display(description="")
    def cover_thumb(self, obj):
        return thumb(obj.cover or (obj.images.first().image if obj.images.exists() else None), 48)


@admin.register(GalleryPhoto)
class GalleryPhotoAdmin(admin.ModelAdmin):
    list_display = ["preview", "caption", "published", "order", "created"]
    list_display_links = ["preview", "caption"]
    list_editable = ["published", "order"]

    @admin.display(description="")
    def preview(self, obj):
        return thumb(obj.image, 56)


@admin.register(SocialLink)
class SocialLinkAdmin(admin.ModelAdmin):
    list_display = ["platform", "handle", "url", "order"]
    list_editable = ["order"]


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ["name", "phone", "email", "short_text", "read", "created"]
    list_filter = ["read"]
    list_editable = ["read"]
    search_fields = ["name", "phone", "email", "text"]
    readonly_fields = ["name", "phone", "email", "text", "created"]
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
