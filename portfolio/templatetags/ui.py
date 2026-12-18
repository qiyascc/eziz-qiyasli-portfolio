from django import template
from django.utils.html import format_html
from django.utils.safestring import mark_safe

register = template.Library()

PATHS = {
    "instagram": '<rect x="2" y="2" width="20" height="20" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".6" fill="currentColor"/>',
    "facebook": '<path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/>',
    "tiktok": '<path d="M9 12a4 4 0 1 0 4 4V2c.6 2.8 2.6 4.6 5.5 5"/>',
    "youtube": '<path d="M2.5 17a24 24 0 0 1 0-10 2 2 0 0 1 1.4-1.4 49.6 49.6 0 0 1 16.2 0A2 2 0 0 1 21.5 7a24 24 0 0 1 0 10 2 2 0 0 1-1.4 1.4 49.6 49.6 0 0 1-16.2 0A2 2 0 0 1 2.5 17"/><path d="m10 15 5-3-5-3z"/>',
    "whatsapp": '<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22z"/><path d="M9 10c0 3 2 5 5 5l1.2-1.2 2 1-.5 1.7C13 17 7 11 8.5 7.3l1.7-.5 1 2z"/>',
    "telegram": '<path d="m22 2-7 20-4-9-9-4z"/><path d="M22 2 11 13"/>',
    "linkedin": '<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-4 0v7h-4v-7a6 6 0 0 1 6-6z"/><rect x="2" y="9" width="4" height="12"/><circle cx="4" cy="4" r="2"/>',
    "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/>',
    "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/>',
    "pin": '<path d="M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "bolt": '<path d="M13 2 3 14h9l-1 8 10-12h-9z"/>',
    "other": '<path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7"/><path d="M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7"/>',
}


@register.simple_tag
def icon(name, size=20):
    return format_html(
        '<svg class="ic" width="{}" height="{}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{}</svg>',
        size, size, mark_safe(PATHS.get(name, PATHS["other"])),
    )


@register.filter
def pad(value, width=2):
    return str(value).zfill(int(width))


@register.simple_tag
def lines(*parts):
    """Heading lines for the reveal animation; one 'a|b' string or several parts. The last line is accented."""
    if len(parts) == 1:
        parts = str(parts[0]).split("|")
    last = len(parts) - 1
    return mark_safe(" ".join(
        format_html('<span class="line"><span{}>{}</span></span>', mark_safe(' class="accent"') if n == last and last else "", part)
        for n, part in enumerate(parts)
    ))


@register.simple_tag
def img(image, alt="", sizes="100vw", lazy=True, cls="", width=960):
    """Responsive <img> with WebP sources and fixed dimensions."""
    if not image:
        return ""
    from ..thumbs import WIDTHS, thumb

    url, w, h = thumb(image, width)
    sources = []
    for size in WIDTHS:
        u, tw, _ = thumb(image, size)
        if tw:
            sources.append(f"{u} {tw}w")
    srcset = ", ".join(dict.fromkeys(sources))
    return format_html(
        '<img src="{}"{}{} alt="{}"{}{} decoding="async">',
        url,
        format_html(' srcset="{}" sizes="{}"', srcset, sizes) if srcset else "",
        format_html(' width="{}" height="{}"', w, h) if w else "",
        alt,
        mark_safe(' loading="lazy"') if lazy else mark_safe(' fetchpriority="high"'),
        format_html(' class="{}"', cls) if cls else "",
    )


@register.filter
def thumb_url(image, width=640):
    if not image:
        return ""
    from ..thumbs import thumb

    return thumb(image, int(width))[0]


@register.filter
def rich(text):
    """Plain text to HTML: blank lines split blocks, '## ' is a heading, '- ' a list item."""
    from django.utils.html import escape

    out = []
    for block in str(text or "").replace("\r\n", "\n").split("\n\n"):
        lines = [ln.strip() for ln in block.strip().split("\n") if ln.strip()]
        if not lines:
            continue
        if lines[0].startswith("## "):
            out.append(f"<h2>{escape(lines[0][3:])}</h2>")
            lines = lines[1:]
            if not lines:
                continue
        if all(ln.startswith("- ") for ln in lines):
            out.append("<ul>" + "".join(f"<li>{escape(ln[2:])}</li>" for ln in lines) + "</ul>")
        else:
            out.append("<p>" + "<br>".join(escape(ln) for ln in lines) + "</p>")
    return mark_safe("".join(out))
