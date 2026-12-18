import json
import re

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils.translation import override

from .models import Area, Article, Category, Message, Project, Service


class SiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("setup_site", verbosity=0)
        cat = Category.objects.get(name="Yaşayış")
        Project.objects.create(title="Şəki məktəbi", city="Bakı", category=cat, featured=True)
        Project.objects.create(title="Gizli", published=False)

    def urls(self):
        names = ["home", "about", "services", "areas", "projects", "gallery", "articles", "faq", "social", "contact"]
        urls = [reverse(n) for n in names] + ["/layiheler/seki-mektebi/"]
        for model in (Service, Area, Article):
            urls += [obj.get_absolute_url() for obj in model.objects.all()]
        return urls

    def test_pages_have_unique_seo(self):
        titles, descriptions = set(), set()
        for url in self.urls():
            res = self.client.get(url)
            self.assertEqual(res.status_code, 200, url)
            html = res.content.decode()
            title = re.search(r"<title>(.*?)</title>", html).group(1)
            description = re.search(r'<meta name="description" content="(.*?)">', html).group(1)
            self.assertLessEqual(len(title), 65, url)
            self.assertNotIn(title, titles, url)
            self.assertNotIn(description, descriptions, url)
            titles.add(title)
            descriptions.add(description)
            self.assertEqual(len(re.findall(r"<h1[ >]", html)), 1, url)
            self.assertIn(f'<link rel="canonical" href="http://testserver{url}">', html)
            graph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S).group(1))
            self.assertIn("Electrician", [g["@type"] for g in graph["@graph"]])

    def russian_urls(self):
        names = ["home", "about", "services", "areas", "projects", "gallery", "articles", "faq", "social", "contact"]
        with override("ru"):
            urls = [reverse(n) for n in names]
            for model in (Service, Area, Article):
                urls += [obj.get_absolute_url() for obj in model.objects.all()]
        return urls

    def test_russian_pages(self):
        titles = set()
        for url in self.russian_urls():
            self.assertTrue(url.startswith("/ru/"), url)
            res = self.client.get(url)
            self.assertEqual(res.status_code, 200, url)
            html = res.content.decode()
            title = re.search(r"<title>(.*?)</title>", html).group(1)
            self.assertLessEqual(len(title), 65, url)
            self.assertNotIn(title, titles, url)
            titles.add(title)
            self.assertIn('<html lang="ru"', html)
            self.assertEqual(len(re.findall(r"<h1[ >]", html)), 1, url)
            self.assertIn(f'<link rel="canonical" href="http://testserver{url}">', html)
            self.assertIn(f'<link rel="alternate" hreflang="ru" href="http://testserver{url}">', html)
            self.assertIn('<link rel="alternate" hreflang="az" href="http://testserver/', html)
            self.assertIn("index, follow", html)
            for word in ("Layihələr", "Xidmətlər", "elektrik ustası"):
                self.assertNotIn(word, html, url)

    def test_languages_link_to_each_other(self):
        az = self.client.get("/elektrik-ustasi/baki/").content.decode()
        self.assertIn('<link rel="alternate" hreflang="ru" href="http://testserver/ru/elektrik/baku/">', az)
        self.assertIn('<link rel="alternate" hreflang="x-default" href="http://testserver/elektrik-ustasi/baki/">', az)
        self.assertIn('<a href="/ru/elektrik/baku/" class="lang" hreflang="ru"', az)
        ru = self.client.get("/ru/elektrik/baku/").content.decode()
        self.assertIn('<a href="/elektrik-ustasi/baki/" class="lang" hreflang="az"', ru)
        self.assertIn("Электрик", ru)

    def test_russian_slugs(self):
        res = self.client.get("/ru/uslugi/elektrik-montaji/")
        self.assertRedirects(res, "/ru/uslugi/elektromontazhnye-raboty/", status_code=301)
        self.assertEqual(self.client.get("/ru/xidmetler/").status_code, 404)
        self.assertEqual(self.client.get("/uslugi/").status_code, 404)

    def test_untranslated_content(self):
        Article.objects.create(title="Yalnız az", body="Mətn")
        self.assertEqual(self.client.get("/meslehetler/yalniz-az/").status_code, 200)
        self.assertEqual(self.client.get("/ru/sovety/yalniz-az/").status_code, 404)
        self.assertNotContains(self.client.get("/ru/sovety/"), "Yalnız az")
        self.assertNotContains(self.client.get("/meslehetler/yalniz-az/"), '<link rel="alternate" hreflang="ru"')
        project = self.client.get("/ru/proekty/seki-mektebi/")
        self.assertContains(project, "noindex, follow")
        self.assertContains(project, "Баку")
        xml = self.client.get("/sitemap.xml").content.decode()
        self.assertNotIn("/ru/proekty/seki-mektebi/", xml)
        self.assertNotIn("/ru/sovety/yalniz-az/", xml)
        Project.objects.filter(slug="seki-mektebi").update(title_ru="Школа в Шеки")
        self.assertContains(self.client.get("/ru/proekty/seki-mektebi/"), "index, follow, max-image-preview")
        self.assertIn("/ru/proekty/seki-mektebi/", self.client.get("/sitemap.xml").content.decode())

    def test_unpublished_and_missing(self):
        self.assertEqual(self.client.get("/layiheler/gizli/").status_code, 404)
        res = self.client.get("/yoxdur/")
        self.assertEqual(res.status_code, 404)
        self.assertContains(res, "noindex", status_code=404)
        self.assertContains(self.client.get("/ru/net/"), "Страница не найдена", status_code=404)

    def test_area_page_lists_local_projects(self):
        self.assertContains(self.client.get("/elektrik-ustasi/baki/"), "Şəki məktəbi")
        self.assertNotContains(self.client.get("/elektrik-ustasi/sumqayit/"), "Şəki məktəbi")

    def test_category_filter(self):
        self.assertContains(self.client.get(reverse("projects"), {"c": "yasayis"}), "Şəki məktəbi")

    def test_sitemap_and_robots(self):
        xml = self.client.get("/sitemap.xml").content.decode()
        for url in self.urls():
            self.assertIn(f"<loc>http://testserver{url}</loc>", xml)
        for url in self.russian_urls():
            self.assertIn(f"<loc>http://testserver{url}</loc>", xml)
        self.assertIn('<xhtml:link rel="alternate" hreflang="ru" href="http://testserver/ru/uslugi/"/>', xml)
        self.assertNotIn("gizli", xml)
        self.assertContains(self.client.get("/robots.txt"), "Sitemap: http://testserver/sitemap.xml")

    def test_contact_form(self):
        res = self.client.post(reverse("contact"), {"name": "Ali", "phone": "+994501112233", "text": "Panel"})
        self.assertRedirects(res, reverse("contact"))
        self.assertEqual(Message.objects.count(), 1)
        self.client.post(reverse("contact"), {"name": "Bot", "phone": "1", "text": "x", "website": "spam"})
        self.assertEqual(Message.objects.count(), 1)
        res = self.client.post("/ru/kontakty/", {"name": "Иван", "phone": "+994501112233", "text": "Щит"})
        self.assertRedirects(res, "/ru/kontakty/")
        self.assertEqual(Message.objects.first().language, "ru")

    def test_admin(self):
        user = User.objects.create_superuser("admin", "", "pass-12345-x")
        self.client.force_login(user)
        models = ["project", "category", "galleryphoto", "service", "area", "article", "faq", "sociallink", "message"]
        for name in models:
            self.assertEqual(self.client.get(reverse(f"admin:portfolio_{name}_changelist")).status_code, 200, name)
        self.assertEqual(self.client.get(reverse("admin:portfolio_project_add")).status_code, 200)
        self.assertEqual(self.client.get(reverse("admin:portfolio_sitesettings_changelist")).status_code, 302)
        self.client.logout()
