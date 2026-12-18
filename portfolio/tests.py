import json
import re

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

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

    def test_unpublished_and_missing(self):
        self.assertEqual(self.client.get("/layiheler/gizli/").status_code, 404)
        res = self.client.get("/yoxdur/")
        self.assertEqual(res.status_code, 404)
        self.assertContains(res, "noindex", status_code=404)

    def test_area_page_lists_local_projects(self):
        self.assertContains(self.client.get("/elektrik-ustasi/baki/"), "Şəki məktəbi")
        self.assertNotContains(self.client.get("/elektrik-ustasi/sumqayit/"), "Şəki məktəbi")

    def test_category_filter(self):
        self.assertContains(self.client.get(reverse("projects"), {"c": "yasayis"}), "Şəki məktəbi")

    def test_sitemap_and_robots(self):
        xml = self.client.get("/sitemap.xml").content.decode()
        for url in self.urls():
            self.assertIn(f"<loc>http://testserver{url}</loc>", xml)
        self.assertNotIn("gizli", xml)
        self.assertContains(self.client.get("/robots.txt"), "Sitemap: http://testserver/sitemap.xml")

    def test_contact_form(self):
        res = self.client.post(reverse("contact"), {"name": "Ali", "phone": "+994501112233", "text": "Panel"})
        self.assertRedirects(res, reverse("contact"))
        self.assertEqual(Message.objects.count(), 1)
        self.client.post(reverse("contact"), {"name": "Bot", "phone": "1", "text": "x", "website": "spam"})
        self.assertEqual(Message.objects.count(), 1)

    def test_admin(self):
        user = User.objects.create_superuser("admin", "", "pass-12345-x")
        self.client.force_login(user)
        models = ["project", "category", "galleryphoto", "service", "area", "article", "faq", "sociallink", "message"]
        for name in models:
            self.assertEqual(self.client.get(reverse(f"admin:portfolio_{name}_changelist")).status_code, 200, name)
        self.assertEqual(self.client.get(reverse("admin:portfolio_project_add")).status_code, 200)
        self.assertEqual(self.client.get(reverse("admin:portfolio_sitesettings_changelist")).status_code, 302)
        self.client.logout()
