from pathlib import Path

import pytest
from PIL import Image, ImageDraw


def checker(size=(128, 128), cell=8):
    image = Image.new("RGB", size)
    pixels = image.load()
    colors = ((238, 238, 238), (204, 204, 204))
    for y in range(size[1]):
        for x in range(size[0]):
            pixels[x, y] = colors[((x // cell) + (y // cell)) & 1]
    return image


@pytest.fixture
def fixtures(tmp_path: Path):
    paths = {}
    simple = checker()
    ImageDraw.Draw(simple).ellipse((32, 32, 95, 95), fill=(220, 40, 60))
    paths["simple"] = tmp_path / "checker-simple.png"
    simple.save(paths["simple"])

    white = checker()
    draw = ImageDraw.Draw(white)
    draw.rectangle((28, 28, 99, 99), fill=(255, 255, 255))
    draw.rectangle((50, 50, 77, 77), fill=(238, 238, 238))
    paths["white"] = tmp_path / "checker-white.png"
    white.save(paths["white"])

    hole = checker()
    draw = ImageDraw.Draw(hole)
    draw.ellipse((20, 20, 107, 107), fill=(20, 110, 230))
    inner = checker((48, 48))
    hole.paste(inner, (40, 40))
    paths["hole"] = tmp_path / "checker-hole.png"
    hole.save(paths["hole"])

    pixel = checker((64, 64), 4)
    draw = ImageDraw.Draw(pixel)
    draw.rectangle((18, 12, 45, 51), fill=(40, 180, 70))
    draw.rectangle((24, 18, 29, 23), fill=(0, 0, 0))
    paths["pixel"] = tmp_path / "checker-pixel.png"
    pixel.save(paths["pixel"])

    alpha = Image.new("RGBA", (32, 32), (100, 20, 200, 255))
    alpha.putpixel((0, 0), (200, 100, 50, 0))
    paths["alpha"] = tmp_path / "alpha.png"
    alpha.save(paths["alpha"])

    low_contrast = Image.new("RGB", (240, 240))
    pixels = low_contrast.load()
    colors = ((254, 254, 254), (245, 244, 244))
    for y in range(240):
        for x in range(240):
            pixels[x, y] = colors[((x // 30) + (y // 30)) & 1]
    draw = ImageDraw.Draw(low_contrast)
    draw.ellipse((40, 40, 199, 199), fill=(240, 50, 30))
    inner = Image.new("RGB", (80, 80))
    inner_pixels = inner.load()
    for y in range(80):
        for x in range(80):
            inner_pixels[x, y] = colors[(((x + 80) // 30) + ((y + 80) // 30)) & 1]
    low_contrast.paste(inner, (80, 80))
    jpeg = tmp_path / "low-contrast.jpg"
    low_contrast.save(jpeg, quality=88)
    with Image.open(jpeg) as compressed:
        paths["low_contrast"] = tmp_path / "low-contrast.png"
        compressed.save(paths["low_contrast"])
    return paths
