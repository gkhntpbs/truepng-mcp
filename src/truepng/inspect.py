from pathlib import Path

from PIL import Image

from .errors import TruePNGError


def alpha_stats(image: Image.Image) -> dict:
    rgba = image if image.mode == "RGBA" else image.convert("RGBA")
    alpha = rgba.getchannel("A")
    histogram = alpha.histogram()
    used = [index for index, count in enumerate(histogram) if count]
    return {
        "width": rgba.width,
        "height": rgba.height,
        "alpha_min": used[0],
        "alpha_max": used[-1],
        "transparent_pixels": histogram[0],
        "semi_transparent_pixels": sum(histogram[1:255]),
        "opaque_pixels": histogram[255],
    }


def inspect_file(path: Path) -> dict:
    try:
        with Image.open(path) as image:
            result = alpha_stats(image)
            result.update({"path": str(path), "format": image.format, "mode": image.mode})
            return result
    except Exception as error:
        raise TruePNGError(f"Cannot decode image: {error}") from error


def verify_file(path: Path, expected_size: tuple[int, int] | None = None) -> dict:
    result = inspect_file(path)
    failures = []
    if result["format"] != "PNG":
        failures.append("file is not PNG")
    if result["mode"] != "RGBA":
        failures.append("image mode is not RGBA")
    if result["alpha_min"] >= 255:
        failures.append("alpha channel is fully opaque")
    if result["alpha_max"] <= 0:
        failures.append("image is fully transparent")
    if expected_size and (result["width"], result["height"]) != expected_size:
        failures.append("dimensions changed")
    with Image.open(path) as image:
        rgba = image.convert("RGBA")
        hidden = sum(1 for r, g, b, a in rgba.get_flattened_data() if a == 0 and (r or g or b))
    if hidden:
        failures.append(f"{hidden} transparent pixels contain hidden RGB")
    result["valid"] = not failures
    result["errors"] = failures
    if failures:
        raise TruePNGError("Validation failed: " + "; ".join(failures))
    return result
