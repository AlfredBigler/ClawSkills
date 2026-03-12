# setup-token

Manage API tokens for external services used by OpenClaw skills.

## Overview

This skill provides a unified way to store, retrieve, and validate API tokens
for third-party services. Tokens are persisted in a local JSON file
(`~/.openclaw/tokens.json`) with restricted file permissions, and can be
overridden at any time by environment variables.

Supported providers (extensible):

| Provider     | Env var override         |
|--------------|--------------------------|
| `openai`     | `OPENAI_API_KEY`         |
| `anthropic`  | `ANTHROPIC_API_KEY`      |
| `github`     | `GITHUB_TOKEN`           |

## Usage

Tool name (conceptual): `setup-token`.

### Store a token

```bash
python scripts/setup_token.py set <provider> <token>
```

### Retrieve a token

```bash
python scripts/setup_token.py get <provider>
```

Returns JSON with the resolved token (env var takes precedence over stored value).

### List configured providers

```bash
python scripts/setup_token.py list
```

### Remove a token

```bash
python scripts/setup_token.py remove <provider>
```

## Implementation

The runtime implementation lives in `scripts/setup_token.py` and is intended
to be called by the main agent or other skills whenever an API key is needed.

Tokens stored on disk are kept in `~/.openclaw/tokens.json` with `0600`
permissions. Environment variables always take precedence over stored values,
so deployments can inject secrets without touching the file.
