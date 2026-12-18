from django.contrib.sitemaps.views import sitemap
from django.urls import path

from . import views
from .sitemaps import ProjectSitemap, StaticSitemap

urlpatterns = [
    path("", views.home, name="home"),
    path("layiheler/", views.projects, name="projects"),
    path("layiheler/<slug:slug>/", views.project, name="project"),
    path("qalereya/", views.gallery, name="gallery"),
    path("sosial/", views.social, name="social"),
    path("elaqe/", views.contact, name="contact"),
    path("robots.txt", views.robots),
    path("sitemap.xml", sitemap, {"sitemaps": {"static": StaticSitemap, "projects": ProjectSitemap}}, name="sitemap"),
]
