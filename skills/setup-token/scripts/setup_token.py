#!/usr/bin/env python3
"""Manage API tokens for external services used by OpenClaw skills."""

import json
import os
import stat
import sys
from pathlib import Path

TOKENS_DIR = Path.home() / ".openclaw"
TOKENS_FILE = TOKENS_DIR / "tokens.json"

# Map of provider name -> environment variable that can override the stored token.
ENV_OVERRIDES: dict[str, str] = {
    "openai": "OPENAI_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
    "github": "GITHUB_TOKEN",
}


def _load_tokens() -> dict[str, str]:
    if not TOKENS_FILE.exists():
        return {}
    try:
        return json.loads(TOKENS_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def _save_tokens(tokens: dict[str, str]) -> None:
    TOKENS_DIR.mkdir(parents=True, exist_ok=True)
    TOKENS_FILE.write_text(json.dumps(tokens, indent=2) + "\n", encoding="utf-8")
    # Restrict permissions to owner only.
    TOKENS_FILE.chmod(stat.S_IRUSR | stat.S_IWUSR)


def set_token(provider: str, token: str) -> dict:
    tokens = _load_tokens()
    tokens[provider] = token
    _save_tokens(tokens)
    return {"ok": True, "provider": provider, "action": "set"}


def get_token(provider: str) -> dict:
    # Environment variable takes precedence.
    env_var = ENV_OVERRIDES.get(provider)
    if env_var:
        env_value = os.environ.get(env_var)
        if env_value:
            return {"ok": True, "provider": provider, "source": "env", "token": env_value}

    tokens = _load_tokens()
    stored = tokens.get(provider)
    if stored:
        return {"ok": True, "provider": provider, "source": "file", "token": stored}

    return {"ok": False, "error": f"No token configured for provider '{provider}'"}


def remove_token(provider: str) -> dict:
    tokens = _load_tokens()
    if provider not in tokens:
        return {"ok": False, "error": f"No stored token for provider '{provider}'"}
    del tokens[provider]
    _save_tokens(tokens)
    return {"ok": True, "provider": provider, "action": "removed"}


def list_providers() -> dict:
    tokens = _load_tokens()
    providers = []
    for name in sorted(set(list(tokens.keys()) + list(ENV_OVERRIDES.keys()))):
        env_var = ENV_OVERRIDES.get(name)
        has_env = bool(env_var and os.environ.get(env_var))
        has_file = name in tokens
        providers.append({
            "provider": name,
            "configured": has_env or has_file,
            "source": "env" if has_env else ("file" if has_file else None),
        })
    return {"ok": True, "providers": providers}


COMMANDS = {
    "set": lambda args: set_token(args[0], args[1]) if len(args) >= 2 else {"ok": False, "error": "Usage: set <provider> <token>"},
    "get": lambda args: get_token(args[0]) if args else {"ok": False, "error": "Usage: get <provider>"},
    "remove": lambda args: remove_token(args[0]) if args else {"ok": False, "error": "Usage: remove <provider>"},
    "list": lambda _args: list_providers(),
}


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print(json.dumps({"ok": False, "error": f"Usage: {sys.argv[0]} <{'|'.join(COMMANDS)}> [args...]"}))
        sys.exit(1)

    command = sys.argv[1]
    result = COMMANDS[command](sys.argv[2:])
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
