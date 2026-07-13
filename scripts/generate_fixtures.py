from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "tests" / "fixtures"


def checker(size=(128, 128), cell=8):
    image = Image.new("RGB", size)
    pixels = image.load()
    colors = ((238, 238, 238), (204, 204, 204))
    for y in range(size[1]):
        for x in range(size[0]):
            pixels[x, y] = colors[((x // cell) + (y // cell)) & 1]
    return image


def main():
    TARGET.mkdir(parents=True, exist_ok=True)
    simple = checker()
    ImageDraw.Draw(simple).ellipse((32, 32, 95, 95), fill=(220, 40, 60))
    simple.save(TARGET / "checker-simple.png")
    white = checker()
    draw = ImageDraw.Draw(white)
    draw.rectangle((28, 28, 99, 99), fill=(255, 255, 255))
    draw.rectangle((50, 50, 77, 77), fill=(238, 238, 238))
    white.save(TARGET / "checker-white.png")
    hole = checker()
    ImageDraw.Draw(hole).ellipse((20, 20, 107, 107), fill=(20, 110, 230))
    hole.paste(checker((48, 48)), (40, 40))
    hole.save(TARGET / "checker-hole.png")
    pixel = checker((64, 64), 4)
    draw = ImageDraw.Draw(pixel)
    draw.rectangle((18, 12, 45, 51), fill=(40, 180, 70))
    draw.rectangle((24, 18, 29, 23), fill=(0, 0, 0))
    pixel.save(TARGET / "checker-pixel.png")
    alpha = Image.new("RGBA", (32, 32), (100, 20, 200, 255))
    alpha.putpixel((0, 0), (200, 100, 50, 0))
    alpha.save(TARGET / "alpha.png")
    photo = Image.new("RGB", (192, 128))
    pixels = photo.load()
    for y in range(photo.height):
        for x in range(photo.width):
            pixels[x, y] = (round(255 * x / photo.width), round(255 * y / photo.height), 90)
    ImageDraw.Draw(photo).ellipse((62, 30, 130, 98), fill=(30, 60, 210))
    photo.save(TARGET / "photo.jpg", quality=92)


if __name__ == "__main__":
    main()
