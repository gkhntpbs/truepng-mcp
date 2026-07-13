import json
import os
import subprocess
import sys


def exchange(messages):
    process = subprocess.run(
        [sys.executable, "-m", "truepng.cli", "mcp"],
        input="".join(json.dumps(message) + "\n" for message in messages),
        capture_output=True,
        text=True,
        check=True,
    )
    return [json.loads(line) for line in process.stdout.splitlines()]


def test_initialize_and_tools_list():
    responses = exchange([
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
    ])
    assert responses[0]["result"]["serverInfo"]["name"] == "truepng-mcp"
    assert {tool["name"] for tool in responses[1]["result"]["tools"]} == {
        "image_to_true_png", "inspect_image_transparency", "verify_true_png"
    }


def test_real_tool_call(fixtures, tmp_path):
    output = tmp_path / "mcp.png"
    responses = exchange([{
        "jsonrpc": "2.0", "id": 3, "method": "tools/call",
        "params": {"name": "image_to_true_png", "arguments": {
            "input_path": str(fixtures["hole"]), "output_path": str(output), "mode": "checker", "overwrite": True
        }},
    }])
    result = responses[0]["result"]["structuredContent"]
    assert result["success"] is True
    assert result["output_path"] == str(output.resolve())
    assert output.exists()


def test_doctor(tmp_path):
    (tmp_path / ".cache").mkdir()
    environment = {**os.environ, "HOME": str(tmp_path)}
    process = subprocess.run(
        [sys.executable, "-m", "truepng.cli", "doctor"],
        capture_output=True,
        text=True,
        env=environment,
    )
    assert process.returncode == 0
    assert "Success: True" in process.stdout
