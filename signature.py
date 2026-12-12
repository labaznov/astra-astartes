"""March15 end title, composited before the final GL frame flip."""
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


COPY = ("OpenAI", "Astra 6.3", "ASTRA...ASTARTES")


def font(size):
    for face in ("seguisb.ttf", "arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(face, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def smooth(value):
    t = np.clip(value, 0, 1)
    return t * t * (3 - 2 * t)


@lru_cache(maxsize=2)
def plates(width, height):
    # Work in a 3840 × 2160 master, cropping to the bottom third.
    company, product, line = COPY
    brand, name, caps = font(172), font(238), font(110)
    mask = Image.new("L", (3840, 720))
    draw = ImageDraw.Draw(mask)
    centre = round(1920 + (brand.getlength(company) - name.getlength(product)) / 2)
    draw.text((centre - 90, 336), company, font=brand, fill=255, anchor="rs")
    draw.text((centre + 90, 346), product, font=name, fill=255, anchor="ls")
    accent = Image.new("L", mask.size)
    draw = ImageDraw.Draw(accent)
    draw.line((centre, 183, centre, 352), fill=233, width=4)
    advance = [caps.getlength(letter) + 26 for letter in line]
    left = 1920 - (sum(advance) - 26) / 2
    for letter, step in zip(line, advance):
        draw.text((left, 506), letter, font=caps, fill=255, anchor="ls")
        left += step
    return tuple(layer.resize((width, height), Image.Resampling.LANCZOS)
                 for layer in (mask, accent))


@lru_cache(maxsize=2)
def overlay(width, height, frame):
    mask, accent = plates(width, height)
    x = np.linspace(-1, 1, width, dtype=np.float32)[None, :]
    y = np.linspace(0, 1, height, dtype=np.float32)[:, None]
    # Feathered travelling reveal followed by a warm glint on frame 315.
    reveal = smooth((frame - 299 - 5 * (x + .45)) / 10)
    delayed = smooth((frame - 307 - 5 * (x + .33)) / 11)
    light = np.exp(-((x + .07 * (y - .43) - (frame - 315) * .112) / .094) ** 2)
    white = np.asarray(mask) * reveal
    gold = np.asarray(accent) * np.where(y < .54, reveal, delayed)
    alpha = np.minimum(255, white + gold).astype("uint8")
    ink = Image.fromarray(alpha)
    halo = np.asarray(ink.filter(ImageFilter.GaussianBlur(width * .005)))
    shade = (.68 * np.exp(-((x / .57) ** 4 + ((y - .48) / .35) ** 2))
             * smooth(y / .24) * smooth((frame - 299) / 12))
    shade += .24 * halo / 255
    shadow = Image.fromarray(np.minimum(255, shade * 255).astype("uint8"))
    tint = np.where((gold > white)[:, :, None], (246, 211, 157), (249, 246, 237))
    sheen = light[:, :, None] * np.array([14, 42, 87], dtype=np.float32)
    colour = Image.fromarray(np.minimum(255, tint + sheen).astype("uint8"))
    glow = Image.fromarray((light * halo * .58).astype("uint8"))
    return shadow, glow, colour, ink


def sign(rgb, width, height, frame):
    if frame < 300:
        return rgb
    rows = height // 3
    count = width * rows * 3
    picture = Image.frombytes("RGB", (width, rows), rgb[:count], "raw", "RGB", 0, -1)
    shadow, glow, colour, ink = overlay(width, rows, min(frame, 322))
    picture.paste((0, 0, 0), mask=shadow)
    picture.paste((255, 195, 106), mask=glow)
    picture.paste(colour, mask=ink)
    return picture.tobytes("raw", "RGB", 0, -1) + rgb[count:]
