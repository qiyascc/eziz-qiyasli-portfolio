from django.core.management.base import BaseCommand

from portfolio.models import Category, Service, SiteSettings

SERVICES = [
    ("Elektrik montajı", "Yeni tikili və təmirdə tam daxili elektrik xətlərinin çəkilməsi."),
    ("Paylayıcı panellər", "Avtomatlar, UZO və sayğac lövhələrinin yığılması və quraşdırılması."),
    ("İşıqlandırma", "Daxili və xarici işıqlandırma, LED və dekorativ həllər."),
    ("Nasazlıqların aradan qaldırılması", "Qısaqapanma, yanma və gərginlik problemlərinin tez tapılması."),
    ("Torpaqlama və mühafizə", "Torpaqlama konturu və ildırımdan mühafizə sistemləri."),
    ("Smart ev və zəif cərəyan", "Ağıllı açarlar, kamera, internet və domofon xətləri."),
]
CATEGORIES = ["Yaşayış", "Kommersiya", "Sənaye", "İşıqlandırma"]


class Command(BaseCommand):
    help = "Create site settings and starter services and categories if they are missing."

    def handle(self, *args, **options):
        SiteSettings.load()
        if not Service.objects.exists():
            for i, (title, text) in enumerate(SERVICES):
                Service.objects.create(title=title, description=text, order=i)
        for i, name in enumerate(CATEGORIES):
            if not Category.objects.filter(name=name).exists():
                Category.objects.create(name=name, order=i)
        self.stdout.write(self.style.SUCCESS("Site is ready."))
