from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("haqqinda/", views.about, name="about"),
    path("xidmetler/", views.services, name="services"),
    path("xidmetler/<slug:slug>/", views.service, name="service"),
    path("elektrik-ustasi/", views.areas, name="areas"),
    path("elektrik-ustasi/<slug:slug>/", views.area, name="area"),
    path("layiheler/", views.projects, name="projects"),
    path("layiheler/<slug:slug>/", views.project, name="project"),
    path("qalereya/", views.gallery, name="gallery"),
    path("meslehetler/", views.articles, name="articles"),
    path("meslehetler/<slug:slug>/", views.article, name="article"),
    path("suallar/", views.faq, name="faq"),
    path("sosial/", views.social, name="social"),
    path("elaqe/", views.contact, name="contact"),
    path("robots.txt", views.robots),
    path("sitemap.xml", views.sitemap, name="sitemap"),
    path("llms.txt", views.llms),
    path("site.webmanifest", views.manifest, name="manifest"),
    path("favicon.ico", views.favicon),
    path("<slug:key>.txt", views.indexnow_key),
]
