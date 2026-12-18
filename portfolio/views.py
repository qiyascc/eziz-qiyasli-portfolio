import json

from django.conf import settings
from django.contrib import messages
from django.db.models import Count, Q
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.templatetags.static import static
from django.urls import reverse

from . import seo
from .forms import MessageForm
from .models import Area, Article, Category, Faq, GalleryPhoto, Project, ProjectImage, Service, SiteSettings, SocialLink

BRAND = "Əziz Qiyaslı"


def fit(*candidates, limit=65):
    """First candidate title that fits in a search result line."""
    return next((c for c in candidates if len(c) <= limit), candidates[-1][:limit])


def page(request, template, ctx=None, *, title, description, crumbs=(), ld=(), image=None, og_type="website",
         robots="index, follow, max-image-preview:large, max-snippet:-1", status=200):
    site = SiteSettings.load()
    areas = list(Area.objects.filter(published=True))
    services = list(Service.objects.all())
    graph = seo.base_graph(request, site, SocialLink.objects.all(), areas, services)
    graph += [seo.breadcrumbs(request, crumbs), *ld]
    context = {
        "seo": {
            "title": title,
            "description": description,
            "image": request.build_absolute_uri(image) if image else seo.site_image(request, site),
            "type": og_type,
            "robots": robots,
            "keywords": ", ".join(seo.KEYWORDS),
        },
        "crumbs": crumbs,
        "ld": seo.dump(graph),
        **(ctx or {}),
    }
    return render(request, template, context, status=status)


def gallery_items(limit=None):
    items = [{"image": p.image, "caption": p.caption, "alt": p.alt, "project": None}
             for p in GalleryPhoto.objects.filter(published=True)]
    for img in ProjectImage.objects.filter(in_gallery=True, project__published=True).select_related("project"):
        items.append({"image": img.image, "caption": img.caption or img.project.title, "alt": img.alt,
                      "project": img.project})
    return items[:limit] if limit else items


def area_names(limit=3):
    return [a.name for a in Area.objects.filter(published=True)[:limit]]


def home(request):
    site = SiteSettings.load()
    projects = Project.live.select_related("category").prefetch_related("images")
    featured = list(projects.filter(featured=True)[:6]) or list(projects[:6])
    faqs = list(Faq.objects.filter(area=None, service=None)[:8])
    places = area_names()
    stats = [
        (projects.count(), "+", "tamamlanmış layihə"),
        (len({p.city.strip().lower() for p in projects if p.city.strip()}), "", "şəhər və rayon"),
        (site.years_experience, "+", "il təcrübə"),
        (len(gallery_items()), "", "foto qalereyada"),
    ]
    where = ", ".join(places) if places else site.location
    return page(request, "portfolio/home.html", {
        "featured": featured,
        "stats": [s for s in stats if s[0]],
        "photos": gallery_items(8),
        "about_paragraphs": [p for p in site.about.split("\n\n") if p.strip()],
        "faqs": faqs,
        "articles": Article.live.all()[:3],
        "where": where,
    },
        title=site.seo_title or fit(
            f"Elektrik ustası {places[0] if places else site.location} — {site.name} | Keyfiyyətli usta",
            f"Elektrik ustası — {site.name}"),
        description=site.meta_description or (
            f"{where} və bütün Azərbaycanda keyfiyyətli elektrik ustası {site.name}: elektrik montajı, panel, "
            "işıqlandırma, təmir. Zəng edin və ya yazın."),
        ld=[seo.faq_page(faqs)],
    )


def about(request):
    site = SiteSettings.load()
    return page(request, "portfolio/about.html", {
        "about_paragraphs": [p for p in site.about.split("\n\n") if p.strip()],
        "project_count": Project.live.count(),
    },
        title=f"{site.name} haqqında — elektrik ustası | Bakı, Azərbaycan",
        description=f"{site.name} kimdir? Bakı, Sumqayıt, Lökbatan və Azərbaycanın digər bölgələrində elektrik işləri "
                    "görən usta haqqında: iş prinsipi, xidmətlər və əlaqə.",
        crumbs=[("Haqqında", reverse("about"))],
        ld=[seo.profile_page(request)],
        image=site.portrait.url if site.portrait else None,
        og_type="profile",
    )


def services(request):
    items = list(Service.objects.all())
    return page(request, "portfolio/services.html", {"services": items},
                title=f"Elektrik ustası xidmətləri — montaj, panel, təmir | {BRAND}",
                description="Elektrik ustası xidmətləri: elektrik montajı, paylayıcı panel, işıqlandırma, rozetka və açar, "
                            "nasazlıqların təmiri, torpaqlama, smart ev. Bakı, Sumqayıt, Lökbatan.",
                crumbs=[("Xidmətlər", reverse("services"))],
                ld=[seo.item_list(request, "Elektrik xidmətləri", items)])


def service(request, slug):
    item = get_object_or_404(Service, slug=slug)
    areas = list(Area.objects.filter(published=True))
    faqs = list(item.faqs.all())
    where = ", ".join(a.name for a in areas[:3]) or "Azərbaycan"
    return page(request, "portfolio/service.html", {
        "service": item, "faqs": faqs, "others": Service.objects.exclude(pk=item.pk),
    },
        title=item.meta_title or fit(
            f"{item.title} — elektrik ustası {areas[0].name if areas else 'Azərbaycan'} | {BRAND}",
            f"{item.title} — elektrik ustası | {BRAND}",
            f"{item.title} | {BRAND}"),
        description=item.meta_description or f"{item.title}: {item.description} {where} üzrə keyfiyyətli usta xidməti."[:165],
        crumbs=[("Xidmətlər", reverse("services")), (item.title, item.get_absolute_url())],
        ld=[seo.service(request, item, areas), seo.faq_page(faqs)],
    )


def areas(request):
    items = list(Area.objects.filter(published=True))
    names = ", ".join(a.name for a in items)
    return page(request, "portfolio/areas.html", {"areas": items},
                title=f"Azərbaycanda elektrik ustası — keyfiyyətli usta | {BRAND}",
                description=f"Azərbaycanda elektrik ustası {BRAND}: {names} və digər şəhər və rayonlarda keyfiyyətli "
                            "elektrik işləri. Ərazinizi seçin və usta çağırın.",
                crumbs=[("Elektrik ustası", reverse("areas"))],
                ld=[seo.item_list(request, "Xidmət əraziləri", items)])


def area(request, slug):
    item = get_object_or_404(Area, slug=slug, published=True)
    all_services = list(Service.objects.all())
    faqs = list(item.faqs.all())
    names = {item.name.lower(), *[d.lower() for d in item.district_items]}
    query = Q()
    for name in names:
        query |= Q(city__iexact=name)
    return page(request, "portfolio/area.html", {
        "area": item, "faqs": faqs, "services": all_services,
        "projects": Project.live.filter(query).prefetch_related("images")[:6],
        "others": Area.objects.filter(published=True).exclude(pk=item.pk),
    },
        title=item.meta_title or f"{item.locative} elektrik ustası — {BRAND} | Keyfiyyətli usta",
        description=item.meta_description or (
            f"{item.locative} elektrik ustası axtarırsınız? {BRAND}: elektrik montajı, panel, işıqlandırma və təmir. "
            f"{item.name} üzrə keyfiyyətli elektrik işləri — zəng edin."),
        crumbs=[("Elektrik ustası", reverse("areas")), (item.name, item.get_absolute_url())],
        ld=[seo.area_service(request, item, all_services), seo.faq_page(faqs)],
    )


def projects(request):
    qs = Project.live.select_related("category").prefetch_related("images")
    categories = Category.objects.annotate(n=Count("projects", filter=Q(projects__published=True))).filter(n__gt=0)
    active = request.GET.get("c")
    if active:
        qs = qs.filter(category__slug=active)
    return page(request, "portfolio/projects.html", {"projects": qs, "categories": categories, "active": active},
                title=f"Elektrik layihələri — görülən işlər | {BRAND}",
                description=f"Elektrik ustası {BRAND} tərəfindən Bakı, Sumqayıt və Azərbaycanın digər şəhərlərində "
                            "tamamlanmış elektrik layihələri: mənzil, ev, ofis, obyekt.",
                crumbs=[("Layihələr", reverse("projects"))],
                ld=[seo.item_list(request, "Elektrik layihələri", list(qs))] if not active else [])


def project(request, slug):
    item = get_object_or_404(Project.live.select_related("category"), slug=slug)
    images = list(item.images.all())
    ordered = list(Project.live.values_list("slug", "title"))
    i = next(n for n, (s, _) in enumerate(ordered) if s == slug)
    nxt = ordered[(i + 1) % len(ordered)] if len(ordered) > 1 else None
    place = f" — {item.city}" if item.city else ""
    cover = item.cover_image
    return page(request, "portfolio/project.html", {
        "project": item,
        "images": images,
        "paragraphs": [p for p in item.description.split("\n\n") if p.strip()],
        "next": nxt,
        "area": Area.objects.filter(published=True, name__iexact=item.city).first() if item.city else None,
    },
        title=item.meta_title or fit(
            f"{item.title}{place} | Elektrik ustası {BRAND}",
            f"{item.title}{place} | {BRAND}",
            f"{item.title} | {BRAND}",
            item.title),
        description=item.meta_description or (
            f"{item.summary or item.description or item.title} {item.city or 'Azərbaycan'} — elektrik ustası {BRAND} "
            "tərəfindən görülən iş: təsvir, görülən işlər və fotolar.")[:165],
        crumbs=[("Layihələr", reverse("projects")), (item.title, item.get_absolute_url())],
        ld=[seo.project(request, item, images)],
        image=cover.url if cover else None,
        og_type="article",
    )


def gallery(request):
    photos = gallery_items()
    return page(request, "portfolio/gallery.html", {"photos": photos},
                title=f"Elektrik işləri — foto qalereya | {BRAND}",
                description="Elektrik ustasının iş fotoları: paylayıcı panellər, elektrik montajı, işıqlandırma və "
                            "obyektlərdən kadrlar. Bakı, Sumqayıt, Lökbatan.",
                crumbs=[("Qalereya", reverse("gallery"))],
                ld=[seo.gallery(request, photos)])


def articles(request):
    items = list(Article.live.all())
    return page(request, "portfolio/articles.html", {"articles": items},
                title=f"Elektrik məsləhətləri — usta tövsiyələri | {BRAND}",
                description="Elektrik ustasından məsləhətlər: avtomat niyə atır, təmirdə elektrik işləri necə planlanır, "
                            "UZO nədir və evdə elektrik təhlükəsizliyi.",
                crumbs=[("Məsləhətlər", reverse("articles"))],
                ld=[seo.item_list(request, "Elektrik məsləhətləri", items)])


def article(request, slug):
    item = get_object_or_404(Article.live, slug=slug)
    site = SiteSettings.load()
    return page(request, "portfolio/article.html", {
        "article": item, "others": Article.live.exclude(pk=item.pk)[:3],
    },
        title=item.meta_title or fit(f"{item.title} | Elektrik ustası {BRAND}", f"{item.title} | {BRAND}", item.title),
        description=item.meta_description or f"{item.summary} Elektrik ustası {BRAND} tərəfindən məsləhət."[:165],
        crumbs=[("Məsləhətlər", reverse("articles")), (item.title, item.get_absolute_url())],
        ld=[seo.article(request, item, site)],
        image=item.cover.url if item.cover else None,
        og_type="article",
    )


def faq(request):
    faqs = list(Faq.objects.select_related("area", "service"))
    return page(request, "portfolio/faq.html", {"faqs": faqs},
                title=f"Elektrik ustası — tez-tez verilən suallar | {BRAND}",
                description="Elektrik ustası haqqında suallar və cavablar: usta necə çağırılır, qiymət necə müəyyən olunur, "
                            "hansı ərazilərə xidmət göstərilir.",
                crumbs=[("Suallar", reverse("faq"))],
                ld=[seo.faq_page(faqs)])


def social(request):
    return page(request, "portfolio/social.html",
                title=f"{BRAND} sosial mediada — elektrik ustası",
                description=f"Elektrik ustası {BRAND} sosial şəbəkələrdə: Instagram, TikTok, WhatsApp və digər hesablar. "
                            "Yeni işlər, videolar və birbaşa əlaqə üçün izləyin.",
                crumbs=[("Sosial media", reverse("social"))])


def contact(request):
    form = MessageForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Mesajınız göndərildi. Tezliklə sizinlə əlaqə saxlanılacaq.")
        return redirect("contact")
    return page(request, "portfolio/contact.html", {"form": form},
                title=f"Elektrik ustası çağır — əlaqə | {BRAND}",
                description=f"Elektrik ustası {BRAND} ilə əlaqə: telefon, WhatsApp və mesaj forması. Bakı, Sumqayıt, "
                            "Lökbatan və Azərbaycanın digər əraziləri.",
                crumbs=[("Əlaqə", reverse("contact"))])


def not_found(request, exception=None):
    return page(request, "404.html", title=f"Səhifə tapılmadı | {BRAND}", description="Səhifə tapılmadı.",
                robots="noindex, follow", status=404)


def robots(request):
    sitemap = request.build_absolute_uri(reverse("sitemap"))
    return HttpResponse(f"User-agent: *\nAllow: /\nDisallow: /admin/\n\nSitemap: {sitemap}\n", content_type="text/plain")


def sitemap(request):
    def entry(path, lastmod=None, images=()):
        return {"loc": request.build_absolute_uri(path), "lastmod": lastmod,
                "images": [request.build_absolute_uri(i.url) for i in images if i]}

    entries = [entry(reverse(name)) for name in
               ["home", "services", "areas", "projects", "gallery", "articles", "about", "faq", "contact", "social"]]
    entries[0]["images"] = [request.build_absolute_uri(static("portfolio/og.png"))]
    entries[4]["images"] = [request.build_absolute_uri(p["image"].url) for p in gallery_items(500)]
    entries += [entry(a.get_absolute_url(), a.updated) for a in Area.objects.filter(published=True)]
    entries += [entry(s.get_absolute_url(), s.updated) for s in Service.objects.all()]
    for p in Project.live.prefetch_related("images"):
        entries.append(entry(p.get_absolute_url(), p.updated, [p.cover, *[i.image for i in p.images.all()]]))
    entries += [entry(a.get_absolute_url(), a.updated, [a.cover]) for a in Article.live.all()]
    return render(request, "portfolio/sitemap.xml", {"entries": entries}, content_type="application/xml")


def llms(request):
    site = SiteSettings.load()
    root = request.build_absolute_uri("/")
    lines = [
        f"# {site.name} — {site.role}",
        "",
        f"> {site.name} is an electrician (elektrik ustası) working in Baku, Sumqayit, Lokbatan and across "
        "Azerbaijan: wiring, distribution panels, lighting, fault repair, grounding and smart home.",
        "",
        "## Pages",
        f"- [Xidmətlər]({root}xidmetler/): services",
        f"- [Xidmət əraziləri]({root}elektrik-ustasi/): service areas",
        f"- [Layihələr]({root}layiheler/): completed projects",
        f"- [Məsləhətlər]({root}meslehetler/): advice articles",
        f"- [Suallar]({root}suallar/): frequently asked questions",
        f"- [Əlaqə]({root}elaqe/): contact",
        "",
        "## Services",
        *[f"- [{s.title}]({request.build_absolute_uri(s.get_absolute_url())}): {s.description}" for s in Service.objects.all()],
        "",
        "## Areas",
        *[f"- [{a.name}]({request.build_absolute_uri(a.get_absolute_url())})" for a in Area.objects.filter(published=True)],
    ]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain; charset=utf-8")


def indexnow_key(request, key):
    if not settings.INDEXNOW_KEY or key != settings.INDEXNOW_KEY:
        raise Http404
    return HttpResponse(settings.INDEXNOW_KEY, content_type="text/plain")


def manifest(request):
    site = SiteSettings.load()
    data = {
        "name": f"{site.name} — {site.role}",
        "short_name": site.name,
        "lang": "az",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#070A0F",
        "theme_color": "#070A0F",
        "icons": [
            {"src": static("portfolio/icon-192.png"), "sizes": "192x192", "type": "image/png"},
            {"src": static("portfolio/icon-512.png"), "sizes": "512x512", "type": "image/png"},
        ],
    }
    return HttpResponse(json.dumps(data, ensure_ascii=False), content_type="application/manifest+json")


def favicon(request):
    return redirect(static("portfolio/favicon.ico"), permanent=True)
