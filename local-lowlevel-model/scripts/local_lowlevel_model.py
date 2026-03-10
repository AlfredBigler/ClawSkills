#!/usr/bin/env python3
import os
import sys
import json
import urllib.request
import urllib.error

DEFAULT_ENDPOINT = os.environ.get("LOCAL_LOWLEVEL_ENDPOINT", "http://local-model-service:5100/v1/chat/completions")
DEFAULT_MODEL = os.environ.get("LOCAL_LOWLEVEL_MODEL", "llama3.2:1b")
DEFAULT_TIMEOUT = float(os.environ.get("LOCAL_LOWLEVEL_TIMEOUT", "8"))


def call_local_model(prompt: str, system: str | None = None, max_tokens: int = 128) -> dict:
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    payload = {
        "model": DEFAULT_MODEL,
        "messages": messages,
        "max_tokens": max_tokens,
    }

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(DEFAULT_ENDPOINT, data=data, headers={"Content-Type": "application/json"})

    try:
        with urllib.request.urlopen(req, timeout=DEFAULT_TIMEOUT) as resp:
            body = resp.read().decode("utf-8")
            j = json.loads(body)
    except urllib.error.HTTPError as e:
        return {"ok": False, "error": f"HTTP {e.code}: {e.reason}"}
    except urllib.error.URLError as e:
        return {"ok": False, "error": f"URL error: {e.reason}"}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "error": f"Unexpected error: {e}"}

    # Expect OpenAI-style response
    choices = j.get("choices") or []
    if not choices:
        return {"ok": False, "error": "No choices returned from local model", "raw": j}

    msg = choices[0].get("message", {})
    content = msg.get("content", "")
    usage = j.get("usage", {})

    return {"ok": True, "content": content, "usage": usage, "raw": j}


if __name__ == "__main__":
    # Simple CLI bridge: read prompt from argv or stdin, print JSON result
    if len(sys.argv) > 1:
        prompt = " ".join(sys.argv[1:])
    else:
        prompt = sys.stdin.read().strip()

    if not prompt:
        print(json.dumps({"ok": False, "error": "No prompt provided"}))
        sys.exit(1)

    result = call_local_model(prompt)
    print(json.dumps(result, ensure_ascii=False))
