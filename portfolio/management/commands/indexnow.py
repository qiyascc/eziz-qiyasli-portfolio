import json
import re
import urllib.request

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Send every sitemap URL to IndexNow (Bing, Yandex and others)."

    def handle(self, *args, **options):
        site, key = settings.SITE_URL.rstrip("/"), settings.INDEXNOW_KEY
        if not site or not key:
            raise CommandError("Set EQ_SITE_URL and EQ_INDEXNOW_KEY first.")
        xml = urllib.request.urlopen(f"{site}/sitemap.xml", timeout=20).read().decode()
        urls = re.findall(r"<loc>(.*?)</loc>", xml)
        payload = {
            "host": site.split("://", 1)[1],
            "key": key,
            "keyLocation": f"{site}/{key}.txt",
            "urlList": urls,
        }
        request = urllib.request.Request(
            "https://api.indexnow.org/indexnow",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json; charset=utf-8"},
        )
        with urllib.request.urlopen(request, timeout=20) as response:
            self.stdout.write(self.style.SUCCESS(f"Sent {len(urls)} URLs, status {response.status}."))
