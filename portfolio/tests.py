from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Category, Message, Project


class SiteTests(TestCase):
    def setUp(self):
        cat = Category.objects.create(name="Yaşayış")
        Project.objects.create(title="Şəki məktəbi", city="Şəki", category=cat, featured=True)
        Project.objects.create(title="Gizli", published=False)

    def test_pages(self):
        for name in ["home", "projects", "gallery", "social", "contact"]:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200)
        self.assertEqual(self.client.get("/layiheler/seki-mektebi/").status_code, 200)
        self.assertEqual(self.client.get("/layiheler/gizli/").status_code, 404)

    def test_category_filter(self):
        res = self.client.get(reverse("projects"), {"c": "yasayis"})
        self.assertContains(res, "Şəki məktəbi")

    def test_contact_form(self):
        res = self.client.post(reverse("contact"), {"name": "Ali", "phone": "+994501112233", "text": "Panel"})
        self.assertRedirects(res, reverse("contact"))
        self.assertEqual(Message.objects.count(), 1)
        self.client.post(reverse("contact"), {"name": "Bot", "phone": "1", "text": "x", "website": "spam"})
        self.assertEqual(Message.objects.count(), 1)

    def test_admin(self):
        user = User.objects.create_superuser("admin", "", "pass-12345-x")
        self.client.force_login(user)
        for name in ["project", "category", "galleryphoto", "service", "sociallink", "message"]:
            self.assertEqual(self.client.get(reverse(f"admin:portfolio_{name}_changelist")).status_code, 200, name)
        self.assertEqual(self.client.get(reverse("admin:portfolio_project_add")).status_code, 200)
        self.assertEqual(self.client.get(reverse("admin:portfolio_sitesettings_changelist")).status_code, 302)
        self.client.logout()
