# Security policy

## Supported versions

Only the latest development version is currently supported. AQARMESH is in alpha and is not yet suitable for hosting sensitive customer data on a public server.

## Reporting a vulnerability

Please do not publish exploitable security details in a public issue. Contact the repository maintainers privately through the security reporting feature on GitHub (when enabled) or another private channel listed in the repository profile. Include affected versions, impact, reproduction steps, and a suggested mitigation when possible.

## Current security limitations

- No administrator authentication or authorization.
- No multi-tenant isolation.
- No production deployment hardening or rate limiting.
- Public catalog URLs are bearer links; anyone with the token can access the catalog.
- Share expiration and full revocation workflow are not yet implemented.

Run locally on `127.0.0.1`. Do not expose the alpha app to the public internet. Do not submit real customer data in issues, pull requests, tests, or public demonstrations.
