import hashlib
from functools import lru_cache
from pathlib import Path

from django.conf import settings
from PIL import Image

WIDTHS = (480, 960, 1600)


@lru_cache(maxsize=4096)
def _render(name, mtime, width):
    src = Path(settings.MEDIA_ROOT) / name
    key = hashlib.md5(f"{name}:{mtime}:{width}".encode()).hexdigest()[:10]
    rel = f"cache/{src.stem}-{width}-{key}.webp"
    dst = Path(settings.MEDIA_ROOT) / rel
    with Image.open(src) as im:
        w, h = im.size
        if not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            out = im.convert("RGB") if im.mode not in ("RGB", "RGBA") else im.copy()
            out.thumbnail((width, width * 4))
            out.save(dst, "WEBP", quality=80, method=4)
    tw = min(w, width)
    return settings.MEDIA_URL + rel, tw, round(h * tw / w)


def thumb(field, width):
    """Return (url, width, height) of a WebP copy no wider than `width`."""
    try:
        return _render(field.name, Path(field.path).stat().st_mtime_ns, width)
    except (OSError, ValueError):
        return field.url, None, None
