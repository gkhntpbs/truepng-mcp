import sys
from pathlib import Path

from PIL import Image, ImageDraw


COLORS = [(0, 0, 0), (255, 255, 255), (128, 128, 128), (255, 0, 255), (0, 80, 255), (255, 128, 0)]


def main():
    source = Path(sys.argv[1]).resolve()
    target = Path(sys.argv[2]).resolve()
    with Image.open(source) as opened:
        image = opened.convert("RGBA")
    width = min(320, image.width)
    height = round(image.height * width / image.width)
    preview = image.resize((width, height), Image.Resampling.LANCZOS)
    sheet = Image.new("RGB", (width * 3, height * 2), "white")
    for index, color in enumerate(COLORS):
        background = Image.new("RGB", preview.size, color)
        background.paste(preview, mask=preview.getchannel("A"))
        sheet.paste(background, ((index % 3) * width, (index // 3) * height))
    sheet.save(target, "PNG")


if __name__ == "__main__":
    main()
