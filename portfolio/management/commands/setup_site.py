from django.core.management.base import BaseCommand

from portfolio import content, content_ru
from portfolio.models import Area, Article, Category, Faq, Service, SiteSettings, ascii_slug


def fill(obj, values):
    """Set Russian fields that are still empty; never touches text that is already there."""
    changed = False
    for name, value in values.items():
        if not getattr(obj, f"{name}_ru"):
            setattr(obj, f"{name}_ru", value)
            changed = True
    if changed:
        obj.save()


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
        self.translate()
        self.stdout.write(self.style.SUCCESS("Site is ready."))

    def translate(self):
        for category in Category.objects.filter(name__in=content_ru.CATEGORIES):
            fill(category, {"name": content_ru.CATEGORIES[category.name]})
        for service in Service.objects.filter(title__in=content_ru.SERVICES):
            fill(service, content_ru.SERVICES[service.title])
        for area in Area.objects.filter(name__in=content_ru.AREAS):
            fill(area, content_ru.AREAS[area.name])
        for faq in Faq.objects.filter(question__in=content_ru.FAQS):
            question, answer = content_ru.FAQS[faq.question]
            fill(faq, {"question": question, "answer": answer})
        for article in Article.objects.filter(title__in=content_ru.ARTICLES):
            fill(article, content_ru.ARTICLES[article.title])
