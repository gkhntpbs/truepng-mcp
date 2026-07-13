import sys
from pathlib import Path

from PIL import Image, ImageDraw


def main():
    before_path = Path(sys.argv[1]).resolve()
    after_path = Path(sys.argv[2]).resolve()
    output_path = Path(sys.argv[3]).resolve()
    with Image.open(before_path) as opened:
        before = opened.convert("RGB")
    with Image.open(after_path) as opened:
        after = opened.convert("RGBA")
    scale = min(2.0, 360 / max(before.width, before.height))
    size = (round(before.width * scale), round(before.height * scale))
    before = before.resize(size, Image.Resampling.NEAREST)
    after = after.resize(size, Image.Resampling.NEAREST)
    margin = 24
    header = 44
    panel = Image.new("RGB", (size[0] * 2 + margin * 3, size[1] + header + margin * 2), (24, 26, 32))
    transparent_background = Image.new("RGB", size, (50, 54, 64))
    transparent_background.paste(after, mask=after.getchannel("A"))
    panel.paste(before, (margin, header + margin))
    panel.paste(transparent_background, (size[0] + margin * 2, header + margin))
    draw = ImageDraw.Draw(panel)
    draw.text((margin, 15), "FAKE CHECKERBOARD", fill=(230, 232, 238))
    draw.text((size[0] + margin * 2, 15), "TRUE ALPHA PNG", fill=(230, 232, 238))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    panel.save(output_path, "PNG", optimize=True)


if __name__ == "__main__":
    main()
