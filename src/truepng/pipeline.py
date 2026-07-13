import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from PIL import Image

from .checker import detect_checker, require_checker, unbake
from .errors import TruePNGError
from .inspect import alpha_stats, verify_file
from .models import ImageReport
from .paths import input_path, output_path


AI_MODELS = {"birefnet-general", "birefnet-general-lite", "isnet-anime"}


def _sanitize(image: Image.Image) -> Image.Image:
    rgba = image.convert("RGBA")
    pixels = rgba.load()
    for y in range(rgba.height):
        for x in range(rgba.width):
            r, g, b, a = pixels[x, y]
            if a == 0 and (r or g or b):
                pixels[x, y] = (0, 0, 0, 0)
    return rgba


def _has_alpha(image: Image.Image) -> bool:
    if image.mode not in {"RGBA", "LA", "PA"} and "transparency" not in image.info:
        return False
    return image.convert("RGBA").getchannel("A").getextrema()[0] < 255


def _save(image: Image.Image, target: Path) -> None:
    temporary = target.with_name(f".{target.name}.{os.getpid()}.tmp")
    try:
        image.save(temporary, format="PNG", optimize=False, compress_level=6)
        os.replace(temporary, target)
    finally:
        temporary.unlink(missing_ok=True)


def _run_ai(source: Path, target: Path, model: str) -> None:
    if not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,63}", model):
        raise TruePNGError(f"Unsupported AI model: {model}")
    environment = os.environ.copy()
    environment.update({
        "OMP_NUM_THREADS": "1",
        "OPENBLAS_NUM_THREADS": "1",
        "MKL_NUM_THREADS": "1",
        "ORT_NUM_THREADS": "1",
        "U2NET_HOME": str(Path.home() / ".cache" / "truepng-mcp"),
        "NUMBA_CACHE_DIR": str(Path.home() / ".cache" / "truepng-mcp" / "numba"),
        "NUMBA_DISABLE_JIT": "1",
    })
    command = [sys.executable, "-m", "truepng.ai_worker", str(source), str(target), model]
    with tempfile.TemporaryFile(mode="w+") as stdout_file, tempfile.TemporaryFile(mode="w+") as stderr_file:
        process = subprocess.Popen(command, stdout=stdout_file, stderr=stderr_file, text=True, env=environment)
        limit_kb = int(environment.get("TRUEPNG_MAX_AI_RSS_MB", "4096")) * 1024
        exceeded = False
        while process.poll() is None:
            try:
                measured = subprocess.run(["/bin/ps", "-o", "rss=", "-p", str(process.pid)], capture_output=True, text=True, timeout=2)
                rss_kb = int(measured.stdout.strip() or 0)
                if rss_kb > limit_kb:
                    exceeded = True
                    process.kill()
                    break
            except (OSError, ValueError, subprocess.SubprocessError):
                pass
            try:
                process.wait(timeout=0.25)
            except subprocess.TimeoutExpired:
                pass
        process.wait()
        stdout_file.seek(0)
        stderr_file.seek(0)
        stdout, stderr = stdout_file.read(), stderr_file.read()
    if exceeded:
        target.unlink(missing_ok=True)
        raise TruePNGError(f"AI fallback exceeded the {limit_kb // 1024} MB memory limit and was stopped")
    if process.returncode:
        message = stderr.strip() or stdout.strip() or "unknown AI worker error"
        raise TruePNGError(f"AI fallback failed: {message}")


def convert(input_value: str, output_value: str | None = None, mode: str = "auto", model: str = "birefnet-general", overwrite: bool = False) -> ImageReport:
    started = time.monotonic()
    source = input_path(input_value)
    target = output_path(source, output_value, overwrite)
    if mode not in {"auto", "checker", "ai", "sanitize"}:
        raise TruePNGError(f"Unsupported mode: {mode}")
    checker = None
    residue = 0.0
    warnings = []
    with Image.open(source) as opened:
        opened.load()
        size = opened.size
        if mode in {"auto", "sanitize"} and _has_alpha(opened):
            result = _sanitize(opened)
            method = "alpha-sanitize"
        elif mode == "sanitize":
            raise TruePNGError("Sanitize mode requires an input with used alpha")
        elif mode == "ai":
            result = None
            method = "ai-background-removal"
        else:
            checker = require_checker(opened) if mode == "checker" else detect_checker(opened)
            if checker:
                result, residue = unbake(opened, checker)
                method = "checker-unbake-hole-aware"
            else:
                result = None
                method = "ai-background-removal"
    if result is None:
        _run_ai(source, target, model)
        with Image.open(target) as ai_image:
            _save(_sanitize(ai_image), target)
    else:
        _save(result, target)
    validation = verify_file(target, size)
    stats = alpha_stats(Image.open(target))
    if residue > 0.1:
        warnings.append(f"Checker residue score is elevated: {residue:.4f}")
    return ImageReport(
        True, str(source), str(target), "image/png", method, checker is not None,
        checker.confidence if checker else 0.0, model if method.startswith("ai") else None,
        stats["width"], stats["height"], validation["alpha_min"], validation["alpha_max"],
        validation["transparent_pixels"], validation["semi_transparent_pixels"],
        round((time.monotonic() - started) * 1000), warnings, residue,
    )
