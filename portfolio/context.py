from .models import Area, Service, SiteSettings, SocialLink

NAV = [
    ("home", "Ana səhifə"),
    ("services", "Xidmətlər"),
    ("projects", "Layihələr"),
    ("gallery", "Qalereya"),
    ("articles", "Məsləhətlər"),
    ("about", "Haqqında"),
    ("contact", "Əlaqə"),
]
MORE = [("areas", "Xidmət əraziləri"), ("faq", "Suallar"), ("social", "Sosial media")]
SECTIONS = {"project": "projects", "service": "services", "article": "articles", "area": "areas"}


def site(request):
    if request.path.startswith("/admin/"):
        return {}
    match = request.resolver_match
    current = match.url_name if match else ""
    return {
        "site": SiteSettings.load(),
        "socials": list(SocialLink.objects.all()),
        "nav": NAV,
        "nav_more": MORE,
        "section": SECTIONS.get(current, current),
        "all_areas": list(Area.objects.filter(published=True)),
        "all_services": list(Service.objects.all()),
        "canonical": request.build_absolute_uri(request.path),
    }
