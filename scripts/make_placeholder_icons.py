#!/usr/bin/env python3
"""Genera iconos PLACEHOLDER (PNG cuadrados) para el plugin.

REEMPLAZAR por el logo oficial de Mateo Finance antes de enviar a revisión.
El archivo plugins/mateo-finance/assets/.placeholder marca que los iconos son
provisorios (validate.py lo advierte; build_zip.sh no lo incluye en el ZIP).
Requiere Pillow:  pip install pillow
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ASSETS = Path(__file__).resolve().parent.parent / "plugins" / "mateo-finance" / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

VARIANTS = {
    "logo.png": (512, "#0F766E", "#FFFFFF"),
    "logo-dark.png": (512, "#5EEAD4", "#042F2E"),
    "icon.png": (256, "#0F766E", "#FFFFFF"),
    "icon-dark.png": (256, "#5EEAD4", "#042F2E"),
}


def font(size):
    for name in ("DejaVuSans-Bold.ttf", "Arial Bold.ttf", "Arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def make(path, size, bg, fg):
    img = Image.new("RGBA", (size, size), bg)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, size - 1, size - 1), radius=size // 5, fill=bg)
    f = font(int(size * 0.62))
    d.text((size / 2, size * 0.46), "M", font=f, fill=fg, anchor="mm")
    band_h = int(size * 0.16)
    d.rectangle((0, size - band_h, size, size), fill="#B91C1C")
    d.text((size / 2, size - band_h / 2), "PLACEHOLDER", font=font(int(size * 0.085)), fill="#FFFFFF", anchor="mm")
    img.save(path, "PNG")


for fname, (size, bg, fg) in VARIANTS.items():
    make(ASSETS / fname, size, bg, fg)
    print("escrito", ASSETS / fname)
(ASSETS / ".placeholder").write_text(
    "Iconos provisorios generados por scripts/make_placeholder_icons.py.\n"
    "Reemplazar por el logo oficial y borrar este archivo.\n"
)
