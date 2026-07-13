# Architecture

The primary input is a flattened RGB image containing a painted transparency checkerboard. The primary output is a same-size RGBA PNG where that checkerboard has been reconstructed as real alpha transparency. The project is not designed as a generic file-format conversion utility.

The package has four execution routes:

1. Existing used alpha is sanitized and written directly.
2. Checker detection samples only the image border and derives an adaptive tolerance from median error and median absolute deviation.
3. Checker reconstruction stores masks in byte arrays and numeric errors in a compact float array. Border-connected checker pixels become transparent. Enclosed components require both parity classes, sufficient extent and area, and strong periodic fit before becoming transparent holes.
4. AI fallback starts a separate Python process, imports `rembg` there, limits compute libraries to one thread, writes the result to disk, and exits. The parent MCP process does not retain the ONNX session.

The CLI and MCP server call the same pipeline. MCP uses newline-delimited JSON-RPC over stdin and stdout. Full-resolution image data is never placed in MCP responses.

Writes use a same-directory temporary PNG followed by atomic replacement. Inputs and outputs are resolved to absolute paths, same-file writes and symlink outputs are rejected, and output dimensions are verified.

The checker design provenance and exact upstream revision are recorded in [UPSTREAM.md](UPSTREAM.md).
