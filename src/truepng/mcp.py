import json
import sys
from pathlib import Path

from .errors import TruePNGError
from .inspect import inspect_file, verify_file
from .paths import input_path
from .pipeline import convert


TOOLS = [
    {
        "name": "image_to_true_png",
        "description": "Recover real alpha transparency from a local image flattened onto a fake PNG checkerboard and write a validated RGBA PNG.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "input_path": {"type": "string"},
                "output_path": {"type": "string"},
                "mode": {"type": "string", "enum": ["auto", "checker", "ai", "sanitize"], "default": "auto"},
                "model": {"type": "string", "default": "birefnet-general"},
                "overwrite": {"type": "boolean", "default": False},
                "return_preview": {"type": "boolean", "default": False},
            },
            "required": ["input_path"],
            "additionalProperties": False,
        },
    },
    {
        "name": "inspect_image_transparency",
        "description": "Inspect image format, mode, dimensions, and alpha statistics.",
        "inputSchema": {"type": "object", "properties": {"input_path": {"type": "string"}}, "required": ["input_path"], "additionalProperties": False},
    },
    {
        "name": "verify_true_png",
        "description": "Verify that a file is a decodable RGBA PNG with used alpha and sanitized hidden RGB.",
        "inputSchema": {"type": "object", "properties": {"input_path": {"type": "string"}}, "required": ["input_path"], "additionalProperties": False},
    },
]


def _response(identifier, result=None, error=None):
    payload = {"jsonrpc": "2.0", "id": identifier}
    if error:
        payload["error"] = {"code": -32000, "message": error}
    else:
        payload["result"] = result
    return payload


def _call(name: str, arguments: dict) -> dict:
    if name == "image_to_true_png":
        report = convert(
            arguments["input_path"], arguments.get("output_path"), arguments.get("mode", "auto"),
            arguments.get("model", "birefnet-general"), arguments.get("overwrite", False),
        ).payload()
    elif name == "inspect_image_transparency":
        report = inspect_file(input_path(arguments["input_path"]))
    elif name == "verify_true_png":
        report = verify_file(input_path(arguments["input_path"]))
    else:
        raise TruePNGError(f"Unknown tool: {name}")
    return {"content": [{"type": "text", "text": json.dumps(report, separators=(",", ":"))}], "structuredContent": report, "isError": False}


def serve() -> None:
    for line in sys.stdin:
        try:
            request = json.loads(line)
            identifier = request.get("id")
            method = request.get("method")
            if method == "initialize":
                result = {"protocolVersion": request.get("params", {}).get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "truepng-mcp", "version": "1.0.0"}}
            elif method == "tools/list":
                result = {"tools": TOOLS}
            elif method == "tools/call":
                params = request.get("params", {})
                result = _call(params.get("name", ""), params.get("arguments", {}))
            elif method == "ping":
                result = {}
            elif method and method.startswith("notifications/"):
                continue
            else:
                raise TruePNGError(f"Unsupported MCP method: {method}")
            if identifier is not None:
                print(json.dumps(_response(identifier, result=result), separators=(",", ":")), flush=True)
        except Exception as error:
            if request.get("id") is not None:
                print(json.dumps(_response(request.get("id"), error=str(error)), separators=(",", ":")), flush=True)
