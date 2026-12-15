"""Erzeugt assets/icon.ico und assets/icon.png (Chip mit Amber-Rahmen und Teal-Balken)."""
import os
from PIL import Image, ImageDraw

def draw(size):
    s = size / 256
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([8*s, 8*s, 248*s, 248*s], radius=44*s, fill=(14, 18, 22, 255),
                        outline=(245, 165, 36, 255), width=max(1, int(10*s)))
    # Pins
    for i in range(3):
        x = (88 + i*40) * s
        for y0, y1 in ((30, 56), (200, 226)):
            d.line([x, y0*s, x, y1*s], fill=(245, 165, 36, 255), width=max(1, int(9*s)))
    # Balken (Auslastung)
    bars = [70, 120, 95, 150]
    for i, h in enumerate(bars):
        x0 = (58 + i*38) * s
        d.rounded_rectangle([x0, (190 - h)*s, x0 + 26*s, 190*s], radius=5*s, fill=(45, 212, 191, 255))
    return img

base = os.path.join(os.path.dirname(__file__), "..", "assets")
big = draw(256)
big.save(os.path.join(base, "icon.png"))
big.save(os.path.join(base, "icon.ico"), sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print("Icon erzeugt")


def draw_app(size, pad=0.0):
    """Vollflächiges App-Symbol (iPad/iPhone runden die Ecken selbst, Transparenz wird dort schwarz).
    pad: Rand für "maskable"-Symbole (Android/Chrome schneiden bis zu 20 % ab)."""
    img = Image.new("RGB", (size, size), (10, 13, 16))
    d = ImageDraw.Draw(img)
    # dezenter Verlauf von oben
    for y in range(size):
        t = y / size
        d.line([0, y, size, y], fill=(int(16 - 6 * t), int(21 - 8 * t), int(26 - 10 * t)))
    inner = size * (1 - 2 * pad)
    off = size * pad
    s = inner / 256
    # Rahmen (Chip) in Amber
    d.rounded_rectangle([off + 40*s, off + 40*s, off + 216*s, off + 216*s], radius=30*s,
                        outline=(245, 165, 36), width=max(2, int(9*s)))
    for i in range(3):
        x = off + (88 + i*40) * s
        for y0, y1 in ((14, 40), (216, 242)):
            d.line([x, off + y0*s, x, off + y1*s], fill=(245, 165, 36), width=max(2, int(8*s)))
        y = off + (88 + i*40) * s
        for x0, x1 in ((14, 40), (216, 242)):
            d.line([off + x0*s, y, off + x1*s, y], fill=(245, 165, 36), width=max(2, int(8*s)))
    # Balken (Auslastung) in Teal
    for i, h in enumerate([52, 96, 74, 120]):
        x0 = off + (68 + i*32) * s
        d.rounded_rectangle([x0, off + (190 - h)*s, x0 + 22*s, off + 190*s], radius=4*s, fill=(45, 212, 191))
    return img


draw_app(180).save(os.path.join(base, "apple-touch-icon.png"))
draw_app(192).save(os.path.join(base, "icon-192.png"))
draw_app(512).save(os.path.join(base, "icon-512.png"))
draw_app(512, pad=0.1).save(os.path.join(base, "icon-maskable-512.png"))
print("App-Symbole erzeugt")
