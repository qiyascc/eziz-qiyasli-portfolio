import json

from django.templatetags.static import static
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.utils.translation import get_language
from django.utils.translation import gettext as _

SEARCH_NAMES = [
    "Əziz Qiyaslı",
    "Eziz Qiyasli",
    "Əziz usta",
    "Elektrik ustası Əziz",
    "Qiyaslı elektrik",
    "Elektrik ustası",
    "Elektrik ustasi",
    "Elektrik usta",
    "Elektrok ustası",
    "Elektrok ustasi",
    "Keyfiyyətli elektrik ustası",
    "Bakı elektrik ustası",
]

KEYWORDS = [
    "elektrik ustası", "elektrik ustasi", "elektrik usta", "elektrok ustası", "elektrok ustasi", "elektrik",
    "keyfiyyətli elektrik", "keyfiyyetli elektrik", "keyfiyyətli usta", "usta", "Əziz Qiyaslı", "Qiyaslı",
    "Bakıda elektrik ustası", "bakida elektrik", "Bakı usta", "baki ustasi", "Sumqayıtda elektrik",
    "sumqayit elektrik", "Lökbatanda elektrik", "lokbatan elektrik", "Azərbaycanda elektrik ustası",
    "azerbaycan elektrik",
]

SEARCH_NAMES_RU = ["Азиз Гияслы", "Электрик Азиз Гияслы", "Мастер-электрик Азиз Гияслы", "Əziz Qiyaslı", "Eziz Qiyasli"]

KEYWORDS_RU = [
    "электрик", "электрик Баку", "электрик в Баку", "вызов электрика", "услуги электрика", "электрик на дом",
    "мастер электрик", "электромонтаж", "электромонтажные работы", "сборка электрощита", "замена проводки",
    "электрик Сумгаит", "электрик в Сумгаите", "электрик Локбатан", "электрик Азербайджан", "Азиз Гияслы",
]


def russian():
    return get_language() == "ru"


def keywords():
    return KEYWORDS_RU if russian() else KEYWORDS


def country():
    return {"@type": "Country", "name": _("Azərbaycan")}


def dump(graph):
    data = {"@context": "https://schema.org", "@graph": [g for g in graph if g]}
    return mark_safe(json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))


def ids(request):
    root = request.build_absolute_uri("/")
    return {"root": root, "business": root + "#business", "person": root + "#person", "website": root + "#website"}


def site_image(request, site):
    if site.og_image:
        return request.build_absolute_uri(site.og_image.url)
    return request.build_absolute_uri(static("portfolio/og.png"))


def base_graph(request, site, socials, areas, services):
    i = ids(request)
    image = site_image(request, site)
    same_as = [s.url for s in socials]
    place_names = [a.tr.name for a in areas]
    title = f"{site.tr.name} — {site.tr.role}"
    business = {
        "@type": "Electrician",
        "@id": i["business"],
        "name": title,
        "alternateName": SEARCH_NAMES_RU if russian() else SEARCH_NAMES,
        "url": i["root"],
        "image": image,
        "logo": request.build_absolute_uri(static("portfolio/icon-512.png")),
        "description": site.own("meta_description") or site.tr.tagline,
        "slogan": site.tr.tagline,
        "founder": {"@id": i["person"]},
        "employee": {"@id": i["person"]},
        "knowsLanguage": "az",
        "areaServed": [{"@type": "City", "name": n} for n in place_names] + [country()],
        "keywords": ", ".join(keywords()),
    }
    if site.phone:
        business["telephone"] = site.phone_link
        business["contactPoint"] = {
            "@type": "ContactPoint",
            "telephone": site.phone_link,
            "contactType": "customer service",
            "areaServed": "AZ",
            "availableLanguage": "az",
        }
    if site.email:
        business["email"] = site.email
    if site.base_city or site.street_address:
        business["address"] = {
            "@type": "PostalAddress",
            "addressCountry": "AZ",
            **({"addressLocality": locality(site.base_city, areas)} if site.base_city else {}),
            **({"streetAddress": site.street_address} if site.street_address else {}),
        }
    if site.latitude is not None and site.longitude is not None:
        business["geo"] = {
            "@type": "GeoCoordinates",
            "latitude": float(site.latitude),
            "longitude": float(site.longitude),
        }
    if same_as:
        business["sameAs"] = same_as
    if services:
        business["hasOfferCatalog"] = {
            "@type": "OfferCatalog",
            "name": _("Elektrik xidmətləri"),
            "itemListElement": [
                {
                    "@type": "Offer",
                    "itemOffered": {
                        "@type": "Service",
                        "name": s.tr.title,
                        "url": request.build_absolute_uri(s.get_absolute_url()),
                    },
                }
                for s in services
            ],
        }
    person = {
        "@type": "Person",
        "@id": i["person"],
        "name": site.tr.name,
        "alternateName": ["Əziz Qiyaslı", "Eziz Qiyasli"] if russian() else ["Eziz Qiyasli", "Əziz usta", "Qiyaslı"],
        "jobTitle": site.tr.role,
        "url": request.build_absolute_uri(reverse("about")),
        "worksFor": {"@id": i["business"]},
        "knowsAbout": [s.tr.title for s in services] or ["Elektrik montajı"],
    }
    if site.portrait:
        person["image"] = request.build_absolute_uri(site.portrait.url)
    if same_as:
        person["sameAs"] = same_as
    website = {
        "@type": "WebSite",
        "@id": i["website"],
        "url": i["root"],
        "name": f"{site.name} — {site.role}",
        "alternateName": [site.name, site.name_ru] if site.name_ru else site.name,
        "inLanguage": ["az", "ru"],
        "publisher": {"@id": i["business"]},
    }
    return [website, business, person]


def locality(city, areas):
    """Name of the base city in the active language, when it matches an area."""
    match = next((a for a in areas if a.name.lower() == city.lower()), None)
    return match.tr.name if match else city


def breadcrumbs(request, crumbs):
    if not crumbs:
        return None
    items = [(_("Ana səhifə"), reverse("home"))] + list(crumbs)
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": n, "name": name, "item": request.build_absolute_uri(url)}
            for n, (name, url) in enumerate(items, 1)
        ],
    }


def faq_page(faqs):
    faqs = list(faqs)
    if not faqs:
        return None
    return {
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": f.tr.question, "acceptedAnswer": {"@type": "Answer", "text": f.tr.answer}}
            for f in faqs
        ],
    }


def service(request, item, areas):
    i = ids(request)
    return {
        "@type": "Service",
        "name": item.tr.title,
        "serviceType": item.tr.title,
        "description": item.own("meta_description") or item.tr.description,
        "url": request.build_absolute_uri(item.get_absolute_url()),
        "provider": {"@id": i["business"]},
        "areaServed": [{"@type": "City", "name": a.tr.name} for a in areas] + [country()],
    }


def area_service(request, area, services):
    i = ids(request)
    return {
        "@type": "Service",
        "name": area.heading,
        "serviceType": _("Elektrik ustası"),
        "url": request.build_absolute_uri(area.get_absolute_url()),
        "provider": {"@id": i["business"]},
        "areaServed": {
            "@type": "City",
            "name": area.tr.name,
            "containedInPlace": country(),
        },
        "hasOfferCatalog": {
            "@type": "OfferCatalog",
            "name": _("%(place)s elektrik xidmətləri") % {"place": area.place},
            "itemListElement": [
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": f"{s.tr.title} — {area.tr.name}"}}
                for s in services
            ],
        },
    }


def project(request, item, images):
    i = ids(request)
    data = {
        "@type": "CreativeWork",
        "name": item.tr.title,
        "headline": item.tr.title,
        "description": item.tr.summary or item.tr.description[:300],
        "url": request.build_absolute_uri(item.get_absolute_url()),
        "creator": {"@id": i["person"]},
        "inLanguage": get_language(),
        "dateModified": item.updated.isoformat(),
    }
    if item.city:
        data["locationCreated"] = {"@type": "Place", "name": item.place}
    if item.year:
        data["dateCreated"] = str(item.year)
    urls = [request.build_absolute_uri(img.image.url) for img in images]
    if item.cover:
        urls.insert(0, request.build_absolute_uri(item.cover.url))
    if urls:
        data["image"] = urls
    return data


def article(request, item, site):
    i = ids(request)
    data = {
        "@type": "Article",
        "headline": item.tr.title,
        "description": item.own("meta_description") or item.tr.summary,
        "url": request.build_absolute_uri(item.get_absolute_url()),
        "mainEntityOfPage": request.build_absolute_uri(item.get_absolute_url()),
        "datePublished": item.created.isoformat(),
        "dateModified": item.updated.isoformat(),
        "inLanguage": get_language(),
        "author": {"@id": i["person"]},
        "publisher": {"@id": i["business"]},
        "image": request.build_absolute_uri(item.cover.url) if item.cover else site_image(request, site),
    }
    return data


def gallery(request, photos):
    if not photos:
        return None
    return {
        "@type": "ImageGallery",
        "name": _("Elektrik işləri — foto qalereya"),
        "url": request.build_absolute_uri(),
        "image": [
            {"@type": "ImageObject", "contentUrl": request.build_absolute_uri(p["image"].url), "caption": p["alt"]}
            for p in photos[:60]
        ],
    }


def profile_page(request):
    i = ids(request)
    return {"@type": "ProfilePage", "url": request.build_absolute_uri(), "mainEntity": {"@id": i["person"]}}


def item_list(request, name, items):
    return {
        "@type": "ItemList",
        "name": name,
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": n,
                "name": obj.label,
                "url": request.build_absolute_uri(obj.get_absolute_url()),
            }
            for n, obj in enumerate(items, 1)
        ],
    }
