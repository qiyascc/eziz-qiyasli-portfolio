from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from portfolio.urls import files

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include(files)),
]
urlpatterns += i18n_patterns(path("", include("portfolio.urls")), prefix_default_language=False)

handler404 = "portfolio.views.not_found"

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
