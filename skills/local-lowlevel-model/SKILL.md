# local-lowlevel-model

Use a local C#/.NET service backed by Ollama to handle small, low-cost tasks instead of Codex/Claude.

## Overview

This skill talks to the `LocalModelService` running on the same Docker network as OpenClaw.

- Service: `local-model-service`
- Port: `5100`
- Endpoint: `POST /v1/chat/completions`
- Default model: `llama3.2:1b`

It is intended for:

- short, repetitive text rewrites
- light classification
- very small code/text helpers

## Usage

Tool name (conceptual): `local-lowlevel-model`.

Given a small prompt or task description, the skill will:

1. Build an OpenAI-compatible `chat.completions` payload
2. POST it to `http://local-model-service:5100/v1/chat/completions`
3. Return the assistant message content and usage stats.

This skill assumes that:

- The `local-model-service` container is reachable as `http://local-model-service:5100`
- Ollama is running with a usable model (default `llama3.2:1b`).

## Implementation

The runtime implementation lives in `scripts/local_lowlevel_model.py` (HTTP client) and is wired via the coding/agent or tools policy so that the main agent can call it when appropriate.

Later we can extend this skill with explicit task IDs (e.g. `text/format`, `classify/log-level`) and richer routing.
