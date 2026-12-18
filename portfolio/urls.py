from django.urls import path
from django.utils.translation import gettext_lazy as _

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path(_("haqqinda/"), views.about, name="about"),
    path(_("xidmetler/"), views.services, name="services"),
    path(_("xidmetler/<slug:slug>/"), views.service, name="service"),
    path(_("elektrik-ustasi/"), views.areas, name="areas"),
    path(_("elektrik-ustasi/<slug:slug>/"), views.area, name="area"),
    path(_("layiheler/"), views.projects, name="projects"),
    path(_("layiheler/<slug:slug>/"), views.project, name="project"),
    path(_("qalereya/"), views.gallery, name="gallery"),
    path(_("meslehetler/"), views.articles, name="articles"),
    path(_("meslehetler/<slug:slug>/"), views.article, name="article"),
    path(_("suallar/"), views.faq, name="faq"),
    path(_("sosial/"), views.social, name="social"),
    path(_("elaqe/"), views.contact, name="contact"),
]

files = [
    path("robots.txt", views.robots),
    path("sitemap.xml", views.sitemap, name="sitemap"),
    path("llms.txt", views.llms),
    path("site.webmanifest", views.manifest, name="manifest"),
    path("favicon.ico", views.favicon),
    path("<slug:key>.txt", views.indexnow_key),
]
