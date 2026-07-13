# Contributing

Contributions are welcome through focused issues and pull requests.

## Development setup

```sh
git clone https://github.com/gkhntpbs/truepng-mcp.git
cd truepng-mcp
uv sync --extra test
uv run pytest -q
```

## Pull requests

- Keep changes scoped and deterministic.
- Add regression coverage for checker detection and hole recovery changes.
- Do not commit user images, model files, cache directories, or generated audit output.
- Preserve input dimensions and source RGB whenever the selected route permits it.
- Run the complete test suite and build before opening a pull request.

```sh
uv run pytest -q
uv build
```

By contributing, you agree that your contribution is licensed under the MIT License.

