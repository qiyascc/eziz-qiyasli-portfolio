import json

from django.conf import settings
from django.contrib import messages
from django.db.models import Count, Q
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.templatetags.static import static
from django.urls import reverse
from django.utils.translation import get_language, get_language_info, override
from django.utils.translation import gettext as _

from . import seo
from .context import SECTIONS
from .forms import MessageForm
from .models import (
    Area, Article, Category, Faq, GalleryPhoto, Project, ProjectImage, Service, SiteSettings, SocialLink,
    other_language,
)

LOCALES = {"az": "az_AZ", "ru": "ru_RU"}
PAGES = ["home", "services", "areas", "projects", "gallery", "articles", "about", "faq", "contact", "social"]


def pick(az, ru):
    """Search copy is written per language, not translated."""
    return ru if get_language() == "ru" else az


def fit(*candidates, limit=65):
    """First candidate title that fits in a search result line."""
    return next((c for c in candidates if len(c) <= limit), candidates[-1][:limit])


def each_language(build):
    urls = {}
    for code, _name in settings.LANGUAGES:
        with override(code):
            urls[code] = build(code)
    return urls


def language_urls(request, obj=None):
    """Path of this page in every language; None where it does not exist."""
    match = request.resolver_match
    if obj is not None:
        return each_language(lambda code: obj.get_absolute_url() if obj.available_in(code) else None)
    if match and match.url_name in PAGES:
        return each_language(lambda code: reverse(match.url_name, kwargs=match.kwargs))
    return each_language(lambda code: None)


def switch_links(request, urls):
    match = request.resolver_match
    section = SECTIONS.get(match.url_name) if match else None
    links = []
    for code, name in settings.LANGUAGES:
        if code == get_language():
            continue
        with override(code):
            url = urls.get(code) or reverse(section or "home")
        links.append({"code": code, "native": name, "name": get_language_info(code)["name_translated"], "url": url})
    return links


def page(request, template, ctx=None, *, title, description, crumbs=(), ld=(), image=None, og_type="website",
         robots="index, follow, max-image-preview:large, max-snippet:-1", status=200, obj=None):
    site = SiteSettings.load()
    areas = list(Area.objects.filter(published=True))
    services = list(Service.objects.all())
    graph = seo.base_graph(request, site, SocialLink.objects.all(), areas, services)
    graph += [seo.breadcrumbs(request, crumbs), *ld]
    urls = language_urls(request, obj)
    lang = get_language()
    indexed = {code: url for code, url in urls.items() if url and (obj is None or obj.complete_in(code))}
    default = indexed.get(settings.LANGUAGE_CODE)
    if obj is not None and lang not in indexed:
        robots = "noindex, follow"
    context = {
        "seo": {
            "title": title,
            "description": description,
            "image": request.build_absolute_uri(image) if image else seo.site_image(request, site),
            "type": og_type,
            "robots": robots,
            "keywords": ", ".join(seo.keywords()),
            "locale": LOCALES[lang],
            "other_locales": [LOCALES[code] for code in indexed if code != lang],
        },
        "canonical": request.build_absolute_uri(request.path),
        "alternates": [(code, request.build_absolute_uri(url)) for code, url in indexed.items()],
        "x_default": request.build_absolute_uri(default) if default else None,
        "switch": switch_links(request, urls),
        "crumbs": crumbs,
        "ld": seo.dump(graph),
        **(ctx or {}),
    }
    return render(request, template, context, status=status)


def find(queryset, slug):
    """Look an object up by its slug in the active language, then by the original one."""
    lang = other_language()
    item = queryset.filter(**{f"slug_{lang}": slug}).first() if lang else None
    item = item or get_object_or_404(queryset, slug=slug)
    if not item.available_in(get_language()):
        raise Http404
    return item


def moved(request, item):
    return redirect(item, permanent=True) if item.get_absolute_url() != request.path else None


def gallery_items(limit=None):
    items = [{"image": p.image, "caption": p.tr.caption, "alt": p.alt, "project": None}
             for p in GalleryPhoto.objects.filter(published=True)]
    for img in ProjectImage.objects.filter(in_gallery=True, project__published=True).select_related("project"):
        items.append({"image": img.image, "caption": img.tr.caption or img.project.tr.title, "alt": img.alt,
                      "project": img.project})
    return items[:limit] if limit else items


def home(request):
    site = SiteSettings.load()
    name = site.tr.name
    projects = Project.live.select_related("category").prefetch_related("images")
    featured = list(projects.filter(featured=True)[:6]) or list(projects[:6])
    faqs = list(Faq.in_language(Faq.objects.filter(area=None, service=None))[:8])
    areas = list(Area.objects.filter(published=True)[:3])
    stats = [
        (projects.count(), "+", _("tamamlanmış layihə")),
        (len({p.city.strip().lower() for p in projects if p.city.strip()}), "", _("şəhər və rayon")),
        (site.years_experience, "+", _("il təcrübə")),
        (len(gallery_items()), "", _("foto qalereyada")),
    ]
    where = ", ".join(a.tr.name for a in areas) if areas else site.tr.location
    where_in = ", ".join(a.place for a in areas) if areas else "в Азербайджане"
    return page(request, "portfolio/home.html", {
        "featured": featured,
        "stats": [s for s in stats if s[0]],
        "photos": gallery_items(8),
        "faqs": faqs,
        "articles": Article.in_language(Article.live.all())[:3],
        "where": where,
    },
        title=site.own("seo_title") or pick(
            fit(f"Elektrik ustası {areas[0].name if areas else site.location} — {name} | Keyfiyyətli usta",
                f"Elektrik ustası — {name}"),
            fit(f"Электрик {areas[0].place if areas else 'в Азербайджане'} — {name} | Услуги электрика",
                f"Электрик — {name}")),
        description=site.own("meta_description") or pick(
            f"{where} və bütün Azərbaycanda keyfiyyətli elektrik ustası {name}: elektrik montajı, panel, "
            "işıqlandırma, təmir. Zəng edin və ya yazın.",
            f"Электрик {name} {where_in} и по всему Азербайджану: электромонтаж, сборка электрощитов, "
            "освещение, ремонт проводки. Звоните или пишите."),
        ld=[seo.faq_page(faqs)],
    )


def about(request):
    site = SiteSettings.load()
    name = site.tr.name
    return page(request, "portfolio/about.html", {"project_count": Project.live.count()},
                title=pick(f"{name} haqqında — elektrik ustası | Bakı, Azərbaycan",
                           f"{name} — электрик в Баку | О мастере"),
                description=pick(
                    f"{name} kimdir? Bakı, Sumqayıt, Lökbatan və Azərbaycanın digər bölgələrində elektrik işləri "
                    "görən usta haqqında: iş prinsipi, xidmətlər və əlaqə.",
                    f"Кто такой {name}? Электрик, который выполняет электромонтажные работы в Баку, Сумгаите, "
                    "Локбатане и других регионах Азербайджана: принципы работы, услуги и контакты."),
                crumbs=[(_("Haqqında"), reverse("about"))],
                ld=[seo.profile_page(request)],
                image=site.portrait.url if site.portrait else None,
                og_type="profile")


def services(request):
    items = list(Service.objects.all())
    brand = SiteSettings.load().tr.name
    return page(request, "portfolio/services.html", {"services": items},
                title=pick(f"Elektrik ustası xidmətləri — montaj, panel, təmir | {brand}",
                           f"Услуги электрика — монтаж, щиты, ремонт | {brand}"),
                description=pick(
                    "Elektrik ustası xidmətləri: elektrik montajı, paylayıcı panel, işıqlandırma, rozetka və açar, "
                    "nasazlıqların təmiri, torpaqlama, smart ev. Bakı, Sumqayıt, Lökbatan.",
                    "Услуги электрика: электромонтаж, распределительные щиты, освещение, розетки и выключатели, "
                    "устранение неисправностей, заземление, умный дом. Баку, Сумгаит, Локбатан."),
                crumbs=[(_("Xidmətlər"), reverse("services"))],
                ld=[seo.item_list(request, _("Elektrik xidmətləri"), items)])


def service(request, slug):
    item = find(Service.objects.all(), slug)
    if response := moved(request, item):
        return response
    brand = SiteSettings.load().tr.name
    areas = list(Area.objects.filter(published=True))
    faqs = list(Faq.in_language(item.faqs.all()))
    title = item.tr.title
    where = ", ".join(a.tr.name for a in areas[:3]) or _("Azərbaycan")
    return page(request, "portfolio/service.html", {
        "service": item, "faqs": faqs, "others": Service.objects.exclude(pk=item.pk),
    },
        title=item.own("meta_title") or pick(
            fit(f"{title} — elektrik ustası {areas[0].name if areas else 'Azərbaycan'} | {brand}",
                f"{title} — elektrik ustası | {brand}",
                f"{title} | {brand}"),
            fit(f"{title} — электрик {areas[0].place if areas else 'в Азербайджане'} | {brand}",
                f"{title} — услуги электрика | {brand}",
                f"{title} | {brand}")),
        description=item.own("meta_description") or pick(
            f"{title}: {item.description} {where} üzrə keyfiyyətli usta xidməti.",
            f"{title}: {item.tr.description} Электрик {brand} — {where}.")[:165],
        crumbs=[(_("Xidmətlər"), reverse("services")), (title, item.get_absolute_url())],
        ld=[seo.service(request, item, areas), seo.faq_page(faqs)],
        obj=item,
    )


def areas(request):
    items = list(Area.objects.filter(published=True))
    brand = SiteSettings.load().tr.name
    names = ", ".join(a.tr.name for a in items)
    return page(request, "portfolio/areas.html", {"areas": items},
                title=pick(f"Azərbaycanda elektrik ustası — keyfiyyətli usta | {brand}",
                           f"Электрик в Азербайджане — вызов мастера | {brand}"),
                description=pick(
                    f"Azərbaycanda elektrik ustası {brand}: {names} və digər şəhər və rayonlarda keyfiyyətli "
                    "elektrik işləri. Ərazinizi seçin və usta çağırın.",
                    f"Электрик {brand} в Азербайджане: {names} и другие города и районы. Качественные "
                    "электромонтажные работы — выберите свой район и вызовите мастера."),
                crumbs=[(_("Elektrik ustası"), reverse("areas"))],
                ld=[seo.item_list(request, _("Xidmət əraziləri"), items)])


def area(request, slug):
    item = find(Area.objects.filter(published=True), slug)
    if response := moved(request, item):
        return response
    brand = SiteSettings.load().tr.name
    all_services = list(Service.objects.all())
    faqs = list(Faq.in_language(item.faqs.all()))
    names = {item.name.lower(), *[d.strip().lower() for d in item.districts.split(",") if d.strip()]}
    query = Q()
    for name in names:
        query |= Q(city__iexact=name)
    return page(request, "portfolio/area.html", {
        "area": item, "faqs": faqs, "services": all_services,
        "projects": Project.live.filter(query).prefetch_related("images")[:6],
        "others": Area.objects.filter(published=True).exclude(pk=item.pk),
    },
        title=item.own("meta_title") or pick(
            f"{item.locative} elektrik ustası — {brand} | Keyfiyyətli usta",
            fit(f"Электрик {item.place} — {brand} | Вызов электрика", f"Электрик {item.place} — {brand}")),
        description=item.own("meta_description") or pick(
            f"{item.locative} elektrik ustası axtarırsınız? {brand}: elektrik montajı, panel, işıqlandırma və təmir. "
            f"{item.name} üzrə keyfiyyətli elektrik işləri — zəng edin.",
            f"Ищете электрика {item.place}? {brand}: электромонтаж, сборка щитов, освещение и ремонт проводки. "
            f"Качественные электромонтажные работы — {item.tr.name}. Звоните."),
        crumbs=[(_("Elektrik ustası"), reverse("areas")), (item.tr.name, item.get_absolute_url())],
        ld=[seo.area_service(request, item, all_services), seo.faq_page(faqs)],
        obj=item,
    )


def projects(request):
    brand = SiteSettings.load().tr.name
    qs = Project.live.select_related("category").prefetch_related("images")
    categories = Category.objects.annotate(n=Count("projects", filter=Q(projects__published=True))).filter(n__gt=0)
    active = request.GET.get("c")
    if active:
        qs = qs.filter(category__slug=active)
    return page(request, "portfolio/projects.html", {"projects": qs, "categories": categories, "active": active},
                title=pick(f"Elektrik layihələri — görülən işlər | {brand}",
                           f"Проекты электрика — выполненные работы | {brand}"),
                description=pick(
                    f"Elektrik ustası {brand} tərəfindən Bakı, Sumqayıt və Azərbaycanın digər şəhərlərində "
                    "tamamlanmış elektrik layihələri: mənzil, ev, ofis, obyekt.",
                    f"Электромонтажные проекты, которые электрик {brand} выполнил в Баку, Сумгаите и других "
                    "городах Азербайджана: квартиры, дома, офисы, объекты."),
                crumbs=[(_("Layihələr"), reverse("projects"))],
                ld=[seo.item_list(request, _("Elektrik layihələri"), list(qs))] if not active else [])


def project(request, slug):
    item = get_object_or_404(Project.live.select_related("category"), slug=slug)
    brand = SiteSettings.load().tr.name
    images = list(item.images.all())
    ordered = list(Project.live.all())
    i = next(n for n, p in enumerate(ordered) if p.pk == item.pk)
    title = item.tr.title
    place = f" — {item.place}" if item.city else ""
    cover = item.cover_image
    text = item.tr.summary or item.tr.description or title
    return page(request, "portfolio/project.html", {
        "project": item,
        "images": images,
        "paragraphs": [p for p in item.tr.description.split("\n\n") if p.strip()],
        "next": ordered[(i + 1) % len(ordered)] if len(ordered) > 1 else None,
        "area": Area.objects.filter(published=True, name__iexact=item.city).first() if item.city else None,
    },
        title=item.own("meta_title") or pick(
            fit(f"{title}{place} | Elektrik ustası {brand}", f"{title}{place} | {brand}", f"{title} | {brand}", title),
            fit(f"{title}{place} | Электрик {brand}", f"{title}{place} | {brand}", f"{title} | {brand}", title)),
        description=item.own("meta_description") or pick(
            f"{text} {item.city or 'Azərbaycan'} — elektrik ustası {brand} tərəfindən görülən iş: təsvir, "
            "görülən işlər və fotolar.",
            f"{text} {item.place or 'Азербайджан'} — работу выполнил электрик {brand}: описание, выполненные "
            "работы и фото.")[:165],
        crumbs=[(_("Layihələr"), reverse("projects")), (title, item.get_absolute_url())],
        ld=[seo.project(request, item, images)],
        image=cover.url if cover else None,
        og_type="article",
        obj=item,
    )


def gallery(request):
    photos = gallery_items()
    brand = SiteSettings.load().tr.name
    return page(request, "portfolio/gallery.html", {"photos": photos},
                title=pick(f"Elektrik işləri — foto qalereya | {brand}", f"Работы электрика — фотогалерея | {brand}"),
                description=pick(
                    "Elektrik ustasının iş fotoları: paylayıcı panellər, elektrik montajı, işıqlandırma və "
                    "obyektlərdən kadrlar. Bakı, Sumqayıt, Lökbatan.",
                    "Фото работ электрика: распределительные щиты, электромонтаж, освещение и кадры с объектов. "
                    "Баку, Сумгаит, Локбатан."),
                crumbs=[(_("Qalereya"), reverse("gallery"))],
                ld=[seo.gallery(request, photos)])


def articles(request):
    items = list(Article.in_language(Article.live.all()))
    brand = SiteSettings.load().tr.name
    return page(request, "portfolio/articles.html", {"articles": items},
                title=pick(f"Elektrik məsləhətləri — usta tövsiyələri | {brand}",
                           f"Советы электрика — рекомендации мастера | {brand}"),
                description=pick(
                    "Elektrik ustasından məsləhətlər: avtomat niyə atır, təmirdə elektrik işləri necə planlanır, "
                    "UZO nədir və evdə elektrik təhlükəsizliyi.",
                    "Советы электрика: почему выбивает автомат, как спланировать электрику при ремонте, "
                    "что такое УЗО и как обеспечить электробезопасность дома."),
                crumbs=[(_("Məsləhətlər"), reverse("articles"))],
                ld=[seo.item_list(request, _("Elektrik məsləhətləri"), items)])


def article(request, slug):
    item = find(Article.live.all(), slug)
    if response := moved(request, item):
        return response
    site = SiteSettings.load()
    brand = site.tr.name
    title = item.tr.title
    return page(request, "portfolio/article.html", {
        "article": item, "others": Article.in_language(Article.live.exclude(pk=item.pk))[:3],
    },
        title=item.own("meta_title") or pick(
            fit(f"{title} | Elektrik ustası {brand}", f"{title} | {brand}", title),
            fit(f"{title} | Электрик {brand}", f"{title} | {brand}", title)),
        description=item.own("meta_description") or pick(
            f"{item.summary} Elektrik ustası {brand} tərəfindən məsləhət.",
            f"{item.tr.summary} Совет электрика — {brand}.")[:165],
        crumbs=[(_("Məsləhətlər"), reverse("articles")), (title, item.get_absolute_url())],
        ld=[seo.article(request, item, site)],
        image=item.cover.url if item.cover else None,
        og_type="article",
        obj=item,
    )


def faq(request):
    faqs = list(Faq.in_language(Faq.objects.select_related("area", "service")))
    brand = SiteSettings.load().tr.name
    return page(request, "portfolio/faq.html", {"faqs": faqs},
                title=pick(f"Elektrik ustası — tez-tez verilən suallar | {brand}",
                           f"Электрик — частые вопросы и ответы | {brand}"),
                description=pick(
                    "Elektrik ustası haqqında suallar və cavablar: usta necə çağırılır, qiymət necə müəyyən olunur, "
                    "hansı ərazilərə xidmət göstərilir.",
                    "Вопросы и ответы об услугах электрика: как вызвать мастера, от чего зависит цена, "
                    "в каких районах выполняются работы."),
                crumbs=[(_("Suallar"), reverse("faq"))],
                ld=[seo.faq_page(faqs)])


def social(request):
    brand = SiteSettings.load().tr.name
    return page(request, "portfolio/social.html",
                title=pick(f"{brand} sosial mediada — elektrik ustası", f"{brand} в соцсетях — электрик"),
                description=pick(
                    f"Elektrik ustası {brand} sosial şəbəkələrdə: Instagram, TikTok, WhatsApp və digər hesablar. "
                    "Yeni işlər, videolar və birbaşa əlaqə üçün izləyin.",
                    f"Электрик {brand} в социальных сетях: Instagram, TikTok, WhatsApp и другие аккаунты. "
                    "Новые работы, видео и прямая связь — подписывайтесь."),
                crumbs=[(_("Sosial media"), reverse("social"))])


def contact(request):
    brand = SiteSettings.load().tr.name
    form = MessageForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        message = form.save(commit=False)
        message.language = get_language()
        message.save()
        messages.success(request, _("Mesajınız göndərildi. Tezliklə sizinlə əlaqə saxlanılacaq."))
        return redirect("contact")
    return page(request, "portfolio/contact.html", {"form": form},
                title=pick(f"Elektrik ustası çağır — əlaqə | {brand}", f"Вызвать электрика — контакты | {brand}"),
                description=pick(
                    f"Elektrik ustası {brand} ilə əlaqə: telefon, WhatsApp və mesaj forması. Bakı, Sumqayıt, "
                    "Lökbatan və Azərbaycanın digər əraziləri.",
                    f"Вызвать электрика: {brand} — телефон, WhatsApp и форма сообщения. Баку, Сумгаит, "
                    "Локбатан и другие районы Азербайджана."),
                crumbs=[(_("Əlaqə"), reverse("contact"))])


def not_found(request, exception=None):
    brand = SiteSettings.load().tr.name
    return page(request, "404.html",
                title=pick(f"Səhifə tapılmadı | {brand}", f"Страница не найдена | {brand}"),
                description=pick("Səhifə tapılmadı.", "Страница не найдена."),
                robots="noindex, follow", status=404)


def robots(request):
    sitemap = request.build_absolute_uri(reverse("sitemap"))
    return HttpResponse(f"User-agent: *\nAllow: /\nDisallow: /admin/\n\nSitemap: {sitemap}\n", content_type="text/plain")


def sitemap(request):
    entries = []

    def add(build, lastmod=None, images=()):
        links = {code: request.build_absolute_uri(url) for code, url in each_language(build).items() if url}
        for loc in links.values():
            entries.append({
                "loc": loc, "lastmod": lastmod, "links": links,
                "default": links.get(settings.LANGUAGE_CODE),
                "images": [request.build_absolute_uri(i if isinstance(i, str) else i.url) for i in images if i],
            })

    def of(obj):
        return lambda code: obj.get_absolute_url() if obj.available_in(code) and obj.complete_in(code) else None

    for name in PAGES:
        images = ()
        if name == "home":
            images = [static("portfolio/og.png")]
        elif name == "gallery":
            images = [p["image"] for p in gallery_items(500)]
        add(lambda code, name=name: reverse(name), images=images)
    for a in Area.objects.filter(published=True):
        add(of(a), a.updated)
    for s in Service.objects.all():
        add(of(s), s.updated)
    for p in Project.live.prefetch_related("images"):
        add(of(p), p.updated, [p.cover, *[i.image for i in p.images.all()]])
    for a in Article.live.all():
        add(of(a), a.updated, [a.cover])
    return render(request, "portfolio/sitemap.xml", {"entries": entries}, content_type="application/xml")


def llms(request):
    site = SiteSettings.load()
    root = request.build_absolute_uri("/")

    def link(obj):
        return request.build_absolute_uri(obj.get_absolute_url())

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
        *[f"- [{s.title}]({link(s)}): {s.description}" for s in Service.objects.all()],
        "",
        "## Areas",
        *[f"- [{a.name}]({link(a)})" for a in Area.objects.filter(published=True)],
    ]
    with override("ru"):
        lines += [
            "",
            "## Russian version",
            f"- [{site.tr.name} — {site.tr.role}]({request.build_absolute_uri(reverse('home'))}): home page in Russian",
            *[f"- [{s.tr.title}]({link(s)}): {s.tr.description}" for s in Service.objects.all()],
            *[f"- [{a.heading}]({link(a)})" for a in Area.objects.filter(published=True)],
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
