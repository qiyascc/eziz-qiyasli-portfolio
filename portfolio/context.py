from .models import SiteSettings, SocialLink

NAV = [
    ("home", "Ana səhifə"),
    ("projects", "Layihələr"),
    ("gallery", "Qalereya"),
    ("social", "Sosial media"),
    ("contact", "Əlaqə"),
]


def site(request):
    if request.path.startswith("/admin/"):
        return {}
    return {
        "site": SiteSettings.load(),
        "socials": list(SocialLink.objects.all()),
        "nav": NAV,
    }
