"""Offline backgrounds drawn with Pillow, in the deck's own colours."""
import hashlib
import pathlib
import random
import tempfile

from PIL import Image, ImageColor, ImageDraw, ImageFilter

SIZE = (2560, 1440)


def _mix(a, b, t):
    x, y = ImageColor.getrgb("#" + a), ImageColor.getrgb("#" + b)
    return tuple(round(i + (j - i) * t) for i, j in zip(x, y))


def mesh(bg, surface, accent, rnd):
    """Soft blurred light fields."""
    img = Image.new("RGB", SIZE, "#" + bg)
    draw = ImageDraw.Draw(img)
    for colour in (_mix(bg, accent, 0.45), _mix(bg, surface, 1.0), _mix(bg, accent, 0.25)):
        x, y, r = rnd.randint(0, SIZE[0]), rnd.randint(0, SIZE[1]), rnd.randint(500, 900)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=colour)
    return img.filter(ImageFilter.GaussianBlur(240))


def rings(bg, surface, accent, rnd):
    """Fine concentric circles from one corner."""
    img = mesh(bg, surface, accent, rnd)
    draw = ImageDraw.Draw(img)
    cx, cy = rnd.choice([(0, 0), (0, SIZE[1])])
    for i, r in enumerate(range(260, 2200, 150)):
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=_mix(bg, accent, max(0.14, 0.8 - i * 0.055)), width=3)
    return img


def waves(bg, surface, accent, rnd):
    """Layered flowing lines."""
    img = mesh(bg, surface, accent, rnd)
    draw = ImageDraw.Draw(img)
    phase = rnd.random() * 6
    for i in range(26):
        points = []
        for x in range(0, SIZE[0] + 40, 40):
            t = x / SIZE[0] * 6.28
            y = 850 + i * 22 + 170 * _wave(t + phase + i * 0.09)
            points.append((x, y))
        draw.line(points, fill=_mix(bg, accent, 0.2 + i * 0.025), width=3)
    return img


def _wave(t):
    t = (t % 6.28318) - 3.14159
    return 4 * t * (3.14159 - abs(t)) / 9.8696


def background(style, bg, surface, accent, seed=0):
    """Write a 2560x1440 PNG and return its path. style: mesh, rings or waves."""
    makers = {"mesh": mesh, "rings": rings, "waves": waves}
    tag = hashlib.sha1(f"{style}{bg}{surface}{accent}{seed}".encode()).hexdigest()[:12]
    path = pathlib.Path(tempfile.gettempdir()) / f"diwan-{tag}.png"
    makers[style](bg, surface, accent, random.Random(seed)).save(path)
    return str(path)
