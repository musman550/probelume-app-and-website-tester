# Security policy

Probelume opens any URL it is given, so **do not expose it to the public internet** without per-user accounts, private-network blocking and rate limits. Keep it on `127.0.0.1` or behind a VPN, and set `APP_PASSWORD`.

## Reporting a vulnerability
Please use GitHub's private vulnerability reporting (Security tab > Report a vulnerability). Do not open a public issue with exploit details. Expect a first reply within a few days.

## Secrets
Never commit `.env`. Use `./token.sh` to set passwords and keys. Revoke any token you shared for a one-off task.
