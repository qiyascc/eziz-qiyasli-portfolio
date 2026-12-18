from PIL import Image, ImageOps

MAX_SIDE = 2200


def shrink(path):
    try:
        with Image.open(path) as im:
            rotated = im.getexif().get(0x0112, 1) != 1
            if max(im.size) <= MAX_SIDE and not rotated:
                return
            fmt = im.format
            im = ImageOps.exif_transpose(im)
            im.thumbnail((MAX_SIDE, MAX_SIDE))
            if fmt == "JPEG" and im.mode != "RGB":
                im = im.convert("RGB")
            im.save(path, fmt, quality=85, optimize=True)
    except (OSError, ValueError):
        pass
