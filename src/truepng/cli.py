import argparse
import json
import os
import sys
from pathlib import Path

from .errors import TruePNGError
from .inspect import inspect_file, verify_file
from .mcp import serve
from .paths import input_path
from .pipeline import convert


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="truepng")
    subparsers = parser.add_subparsers(dest="command")
    convert_parser = subparsers.add_parser("convert")
    convert_parser.add_argument("input", nargs="?")
    convert_parser.add_argument("-o", "--output")
    convert_parser.add_argument("--mode", choices=["auto", "checker", "ai", "sanitize"], default="auto")
    convert_parser.add_argument("--model", default="birefnet-general")
    convert_parser.add_argument("--force", action="store_true")
    convert_parser.add_argument("--json", action="store_true")
    inspect_parser = subparsers.add_parser("inspect")
    inspect_parser.add_argument("input")
    inspect_parser.add_argument("--json", action="store_true")
    verify_parser = subparsers.add_parser("verify")
    verify_parser.add_argument("input")
    verify_parser.add_argument("--json", action="store_true")
    subparsers.add_parser("mcp")
    subparsers.add_parser("doctor")
    return parser


def _doctor() -> dict:
    os.environ.setdefault("NUMBA_DISABLE_JIT", "1")
    os.environ.setdefault("NUMBA_CACHE_DIR", str(Path.home() / ".cache" / "truepng-mcp" / "numba"))
    checks = {
        "executable": bool(Path(sys.argv[0]).exists()),
        "python": sys.version_info[:2] >= (3, 11),
        "pillow": True,
        "cache_writable": os.access(Path.home() / ".cache", os.W_OK),
        "mcp_tools": len(__import__("truepng.mcp", fromlist=["TOOLS"]).TOOLS) == 3,
    }
    try:
        import rembg
        checks["rembg"] = True
        checks["onnxruntime"] = bool(__import__("onnxruntime"))
    except ImportError:
        checks["rembg"] = False
        checks["onnxruntime"] = False
    checks["success"] = all(value for key, value in checks.items() if key not in {"rembg", "onnxruntime"})
    return checks


def _print_report(report: dict, as_json: bool) -> None:
    if as_json:
        print(json.dumps(report, separators=(",", ":")))
        return
    for key, value in report.items():
        print(f"{key.replace('_', ' ').title()}: {value}")


def main() -> None:
    arguments = sys.argv[1:]
    commands = {"convert", "inspect", "verify", "mcp", "doctor"}
    if arguments and arguments[0] not in commands and arguments[0] not in {"-h", "--help"}:
        arguments.insert(0, "convert")
    args = _parser().parse_args(arguments)
    try:
        if args.command == "mcp":
            serve()
            return
        if args.command == "doctor":
            report = _doctor()
            _print_report(report, False)
            raise SystemExit(0 if report["success"] else 1)
        if args.command == "inspect":
            _print_report(inspect_file(input_path(args.input)), args.json)
            return
        if args.command == "verify":
            _print_report(verify_file(input_path(args.input)), args.json)
            return
        if not args.input:
            raise TruePNGError("An input path is required")
        report = convert(args.input, args.output, args.mode, args.model, args.force).payload()
        _print_report(report, args.json)
    except TruePNGError as error:
        if getattr(args, "json", False):
            print(json.dumps({"success": False, "error": str(error)}, separators=(",", ":")))
        else:
            print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
