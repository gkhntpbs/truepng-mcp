# Testing

Install test dependencies and run the suite:

```sh
uv sync --extra test
uv run pytest -q
```

The suite generates deterministic fixtures for a basic checker, white foreground, an enclosed checker hole, pixel art, and existing hidden RGB under alpha. It exercises direct conversion, PNG validation, MCP initialization, tool discovery, and a real MCP image conversion.

Run a CLI smoke test and build an audit sheet:

```sh
uv run truepng tests/fixtures/checker-hole.png -o /tmp/checker-hole-output.png --force --json
uv run python scripts/create_audit.py /tmp/checker-hole-output.png audit/checker-hole-contact-sheet.png
```

The audit sheet composites the result over black, white, mid-gray, magenta, blue, and orange.

The optional AI integration test requires `uv sync --extra ai --extra test` and downloads the selected model on first use. Because the model download and inference are materially heavier, it is intentionally excluded from the deterministic default suite and should be run explicitly:

```sh
uv run truepng tests/fixtures/photo.jpg --mode ai --model birefnet-general --force --json
```

