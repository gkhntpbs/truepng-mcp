from pathlib import Path

from .errors import TruePNGError


FORMATS = {".png", ".jpg", ".jpeg", ".webp"}


def input_path(value: str) -> Path:
    path = Path(value).expanduser().resolve(strict=True)
    if not path.is_file():
        raise TruePNGError(f"Input is not a file: {path}")
    if path.suffix.lower() not in FORMATS:
        raise TruePNGError(f"Unsupported input format: {path.suffix or '(none)'}")
    return path


def output_path(source: Path, value: str | None, overwrite: bool) -> Path:
    target = Path(value).expanduser() if value else source.with_name(f"{source.stem}.true.png")
    if target.suffix.lower() != ".png":
        target = target.with_suffix(".png")
    target = target.resolve()
    if target == source:
        raise TruePNGError("Input and output paths must differ")
    if target.is_symlink():
        raise TruePNGError(f"Refusing to write through symlink: {target}")
    if target.exists() and not overwrite:
        index = 1
        base = target.with_suffix("")
        while True:
            candidate = Path(f"{base}.{index}.png")
            if not candidate.exists():
                target = candidate
                break
            index += 1
    target.parent.mkdir(parents=True, exist_ok=True)
    return target
