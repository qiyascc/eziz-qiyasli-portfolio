from django.contrib import messages
from django.db.models import Count
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import MessageForm
from .models import Category, GalleryPhoto, Project, ProjectImage, Service, SiteSettings


def gallery_items(limit=None):
    items = [
        {"url": p.image.url, "caption": p.caption, "project": None}
        for p in GalleryPhoto.objects.filter(published=True)
    ]
    for img in ProjectImage.objects.filter(in_gallery=True, project__published=True).select_related("project"):
        items.append({"url": img.image.url, "caption": img.caption or img.project.title, "project": img.project})
    return items[:limit] if limit else items


def home(request):
    projects = Project.live.select_related("category").prefetch_related("images")
    featured = list(projects.filter(featured=True)[:6]) or list(projects[:6])
    site = SiteSettings.load()
    stats = [
        (projects.count(), "+", "tamamlanmış layihə"),
        (len({p.city.strip().lower() for p in projects if p.city.strip()}), "", "şəhər və rayon"),
        (site.years_experience, "+", "il təcrübə"),
        (len(gallery_items()), "", "foto qalereyada"),
    ]
    return render(request, "portfolio/home.html", {
        "featured": featured,
        "services": Service.objects.all(),
        "stats": stats,
        "photos": gallery_items(8),
        "about_paragraphs": [p for p in site.about.split("\n\n") if p.strip()],
    })


def projects(request):
    qs = Project.live.select_related("category").prefetch_related("images")
    categories = Category.objects.annotate(n=Count("projects")).filter(n__gt=0)
    active = request.GET.get("c")
    if active:
        qs = qs.filter(category__slug=active)
    return render(request, "portfolio/projects.html", {
        "projects": qs, "categories": categories, "active": active,
    })


def project(request, slug):
    item = get_object_or_404(Project.live.select_related("category"), slug=slug)
    ordered = list(Project.live.values_list("slug", "title"))
    i = next(n for n, (s, _) in enumerate(ordered) if s == slug)
    nxt = ordered[(i + 1) % len(ordered)] if len(ordered) > 1 else None
    return render(request, "portfolio/project.html", {
        "project": item,
        "images": item.images.all(),
        "paragraphs": [p for p in item.description.split("\n\n") if p.strip()],
        "next": nxt,
    })


def gallery(request):
    return render(request, "portfolio/gallery.html", {"photos": gallery_items()})


def social(request):
    return render(request, "portfolio/social.html")


def contact(request):
    form = MessageForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Mesajınız göndərildi. Tezliklə sizinlə əlaqə saxlanılacaq.")
        return redirect("contact")
    return render(request, "portfolio/contact.html", {"form": form})


def robots(request):
    sitemap = request.build_absolute_uri(reverse("sitemap"))
    return HttpResponse(f"User-agent: *\nDisallow: /admin/\nSitemap: {sitemap}\n", content_type="text/plain")
