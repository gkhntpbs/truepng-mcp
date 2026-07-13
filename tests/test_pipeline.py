from PIL import Image

from truepng.pipeline import convert


def test_simple_checker(fixtures, tmp_path):
    report = convert(str(fixtures["simple"]), str(tmp_path / "out.png"), "checker", overwrite=True)
    assert report.method == "checker-unbake-hole-aware"
    assert report.transparent_pixels > 8000
    with Image.open(report.output_path) as image:
        assert image.getpixel((64, 64))[3] == 255
        assert image.getpixel((0, 0)) == (0, 0, 0, 0)


def test_white_foreground_is_preserved(fixtures, tmp_path):
    report = convert(str(fixtures["white"]), str(tmp_path / "white.png"), "checker", overwrite=True)
    with Image.open(report.output_path) as image:
        assert image.getpixel((35, 35))[3] == 255
        assert image.getpixel((60, 60))[3] == 255


def test_enclosed_checker_hole_is_transparent(fixtures, tmp_path):
    report = convert(str(fixtures["hole"]), str(tmp_path / "hole.png"), "checker", overwrite=True)
    with Image.open(report.output_path) as image:
        assert image.getpixel((64, 64))[3] == 0
        assert image.getpixel((30, 64))[3] == 255
        assert image.getpixel((0, 0))[3] == 0


def test_pixel_art_has_no_blur(fixtures, tmp_path):
    report = convert(str(fixtures["pixel"]), str(tmp_path / "pixel.png"), "checker", overwrite=True)
    with Image.open(report.output_path) as image:
        assert image.getpixel((20, 20)) == (40, 180, 70, 255)
        assert report.semi_transparent_pixels == 0


def test_existing_alpha_is_sanitized(fixtures, tmp_path):
    report = convert(str(fixtures["alpha"]), str(tmp_path / "alpha-out.png"), overwrite=True)
    assert report.method == "alpha-sanitize"
    with Image.open(report.output_path) as image:
        assert image.getpixel((0, 0)) == (0, 0, 0, 0)


def test_low_contrast_compressed_checker(fixtures, tmp_path):
    report = convert(str(fixtures["low_contrast"]), str(tmp_path / "low-contrast-output.png"), "checker", overwrite=True)
    assert report.checker_detected is True
    with Image.open(report.output_path) as image:
        assert image.getpixel((0, 0))[3] == 0
        assert image.getpixel((120, 120))[3] == 0
        assert image.getpixel((60, 120))[3] == 255
