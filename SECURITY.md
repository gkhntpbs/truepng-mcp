# Security Policy

## Supported versions

Security fixes are applied to the latest release.

## Reporting a vulnerability

Do not open a public issue for a vulnerability. Use GitHub private vulnerability reporting on the repository Security tab and include:

- Affected version
- Reproduction steps
- Expected and observed behavior
- Potential impact
- Suggested mitigation, if available

Do not include secrets, private images, or personal filesystem contents in the report.

## Security model

`truepng` processes local image paths and writes local PNG files. It does not start a network listener. MCP communication uses stdio. AI models are downloaded by rembg on first use and cached under the current user account.

