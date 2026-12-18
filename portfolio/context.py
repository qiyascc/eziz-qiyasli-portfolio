from django.utils.translation import get_language
from django.utils.translation import gettext_lazy as _

from .models import Area, Service, SiteSettings, SocialLink

NAV = [
    ("home", _("Ana səhifə")),
    ("services", _("Xidmətlər")),
    ("projects", _("Layihələr")),
    ("gallery", _("Qalereya")),
    ("articles", _("Məsləhətlər")),
    ("about", _("Haqqında")),
    ("contact", _("Əlaqə")),
]
MORE = [("areas", _("Xidmət əraziləri")), ("faq", _("Suallar")), ("social", _("Sosial media"))]
SECTIONS = {"project": "projects", "service": "services", "article": "articles", "area": "areas"}


def site(request):
    if request.path.startswith("/admin/"):
        return {}
    match = request.resolver_match
    current = match.url_name if match else ""
    areas = list(Area.objects.filter(published=True))
    return {
        "site": SiteSettings.load(),
        "socials": list(SocialLink.objects.all()),
        "nav": NAV,
        "nav_more": MORE,
        "section": SECTIONS.get(current, current),
        "all_areas": areas,
        "all_services": list(Service.objects.all()),
        "area_names": ", ".join(a.tr.name for a in areas),
        "area_places": ", ".join(a.place for a in areas),
        "lang": get_language(),
    }
