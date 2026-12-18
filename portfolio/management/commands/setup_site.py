from django.core.management.base import BaseCommand

from portfolio import content
from portfolio.models import Area, Article, Category, Faq, Service, SiteSettings, ascii_slug


class Command(BaseCommand):
    help = "Create site settings and starter services, areas, questions and articles that are missing."

    def handle(self, *args, **options):
        SiteSettings.load()
        for i, name in enumerate(content.CATEGORIES):
            Category.objects.get_or_create(name=name, defaults={"order": i})
        for i, data in enumerate(content.SERVICES):
            service, created = Service.objects.get_or_create(title=data["title"], defaults={**data, "order": i})
            if not created and not service.body:
                service.body = data["body"]
                service.save()
        for i, data in enumerate(content.AREAS):
            faqs = data["faqs"]
            fields = {k: v for k, v in data.items() if k != "faqs"}
            area, created = Area.objects.get_or_create(slug=ascii_slug(data["name"]), defaults={**fields, "order": i})
            if created:
                for n, (question, answer) in enumerate(faqs):
                    Faq.objects.create(area=area, question=question, answer=answer, order=n)
        if not Faq.objects.filter(area=None, service=None).exists():
            for n, (question, answer) in enumerate(content.FAQS):
                Faq.objects.create(question=question, answer=answer, order=n)
        for data in content.ARTICLES:
            Article.objects.get_or_create(slug=ascii_slug(data["title"]), defaults=data)
        self.stdout.write(self.style.SUCCESS("Site is ready."))
