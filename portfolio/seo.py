import json

from django.templatetags.static import static
from django.utils.safestring import mark_safe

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
    place_names = [a.name for a in areas]
    business = {
        "@type": "Electrician",
        "@id": i["business"],
        "name": f"{site.name} — {site.role}",
        "alternateName": SEARCH_NAMES,
        "url": i["root"],
        "image": image,
        "logo": request.build_absolute_uri(static("portfolio/icon-512.png")),
        "description": site.meta_description or site.tagline,
        "slogan": site.tagline,
        "founder": {"@id": i["person"]},
        "employee": {"@id": i["person"]},
        "knowsLanguage": "az",
        "areaServed": [{"@type": "City", "name": n} for n in place_names]
        + [{"@type": "Country", "name": "Azərbaycan"}],
        "keywords": ", ".join(KEYWORDS),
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
            **({"addressLocality": site.base_city} if site.base_city else {}),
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
            "name": "Elektrik xidmətləri",
            "itemListElement": [
                {
                    "@type": "Offer",
                    "itemOffered": {
                        "@type": "Service",
                        "name": s.title,
                        "url": request.build_absolute_uri(s.get_absolute_url()),
                    },
                }
                for s in services
            ],
        }
    person = {
        "@type": "Person",
        "@id": i["person"],
        "name": site.name,
        "alternateName": ["Eziz Qiyasli", "Əziz usta", "Qiyaslı"],
        "jobTitle": site.role,
        "url": request.build_absolute_uri("/haqqinda/"),
        "worksFor": {"@id": i["business"]},
        "knowsAbout": [s.title for s in services] or ["Elektrik montajı"],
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
        "alternateName": site.name,
        "inLanguage": "az",
        "publisher": {"@id": i["business"]},
    }
    return [website, business, person]


def breadcrumbs(request, crumbs):
    if not crumbs:
        return None
    items = [("Ana səhifə", "/")] + list(crumbs)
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
            {"@type": "Question", "name": f.question, "acceptedAnswer": {"@type": "Answer", "text": f.answer}}
            for f in faqs
        ],
    }


def service(request, item, areas):
    i = ids(request)
    return {
        "@type": "Service",
        "name": item.title,
        "serviceType": item.title,
        "description": item.meta_description or item.description,
        "url": request.build_absolute_uri(item.get_absolute_url()),
        "provider": {"@id": i["business"]},
        "areaServed": [{"@type": "City", "name": a.name} for a in areas]
        + [{"@type": "Country", "name": "Azərbaycan"}],
    }


def area_service(request, area, services):
    i = ids(request)
    return {
        "@type": "Service",
        "name": f"{area.locative} elektrik ustası",
        "serviceType": "Elektrik ustası",
        "url": request.build_absolute_uri(area.get_absolute_url()),
        "provider": {"@id": i["business"]},
        "areaServed": {
            "@type": "City",
            "name": area.name,
            "containedInPlace": {"@type": "Country", "name": "Azərbaycan"},
        },
        "hasOfferCatalog": {
            "@type": "OfferCatalog",
            "name": f"{area.locative} elektrik xidmətləri",
            "itemListElement": [
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": f"{s.title} — {area.name}"}}
                for s in services
            ],
        },
    }


def project(request, item, images):
    i = ids(request)
    data = {
        "@type": "CreativeWork",
        "name": item.title,
        "headline": item.title,
        "description": item.summary or item.description[:300],
        "url": request.build_absolute_uri(item.get_absolute_url()),
        "creator": {"@id": i["person"]},
        "inLanguage": "az",
        "dateModified": item.updated.isoformat(),
    }
    if item.city:
        data["locationCreated"] = {"@type": "Place", "name": item.city}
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
        "headline": item.title,
        "description": item.meta_description or item.summary,
        "url": request.build_absolute_uri(item.get_absolute_url()),
        "mainEntityOfPage": request.build_absolute_uri(item.get_absolute_url()),
        "datePublished": item.created.isoformat(),
        "dateModified": item.updated.isoformat(),
        "inLanguage": "az",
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
        "name": "Elektrik işləri — foto qalereya",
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
                "name": str(obj),
                "url": request.build_absolute_uri(obj.get_absolute_url()),
            }
            for n, obj in enumerate(items, 1)
        ],
    }
