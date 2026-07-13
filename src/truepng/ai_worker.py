import sys
from pathlib import Path

from PIL import Image


def main() -> None:
    if len(sys.argv) != 4:
        raise SystemExit("AI worker requires input, output, and model")
    try:
        from rembg import new_session, remove
    except ImportError as error:
        raise SystemExit("rembg is not installed; run install.sh with TRUEPNG_INSTALL_AI=1") from error
    source, target, model = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    session = new_session(model)
    with Image.open(source) as image:
        output = remove(image, session=session)
        output.convert("RGBA").save(target, "PNG", optimize=False, compress_level=6)


if __name__ == "__main__":
    main()
