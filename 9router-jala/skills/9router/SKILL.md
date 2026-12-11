---
name: 9router
description: Entry point for 9Router — local/remote AI gateway with OpenAI-compatible REST for chat, image, TTS, embeddings, web search, web fetch. Use when the user mentions 9Router, NINEROUTER_URL, or wants AI without writing provider boilerplate. For configuring Codex, OpenCode, or Claude Code itself as a 9Router provider (prompts "Setup"/"Setup Codex"/"Setup OpenCode"/"Setup Claude" and their "Revert Setup" counterparts), read 9router-setup; for API requests, this skill covers setup and indexes capability skills.
---

# 9Router

Local/remote AI gateway exposing OpenAI-compatible REST. One key, many providers, auto-fallback.

## Setup

The JALA gateway is already deployed at `https://9router.jala.tech`; do not
install a server or ask for a gateway URL. API keys are supplied by the JALA admin.

Before executing any capability, read [credentials and helper](references/authentication.md)
and [JALA model defaults](references/models.md). Use the bundled
`gateway.py run <skill> --body request.json` to apply the fixed URL, saved key,
configured models, live catalog checks, and TTS/Exa translations. Resolve the
helper at `<plugin-root>/scripts/gateway.py` from this skill's installation path.
Check configuration with `gateway.py status`; the helper uses the fixed URL and
saved key even when `NINEROUTER_URL` and `NINEROUTER_KEY` are absent from the shell.
If no key is configured, launch `setup-web --no-open` and open its local URL
for the user; never inspect the key field or ask for the key in chat. This
general 9Router setup saves the plugin key only and never changes any
harness's provider configuration. Afterward, ask, “Would you also like to set
up this harness to use 9Router?” Run a harness provider workflow only after
an explicit yes.

When the user wants a harness itself to use JALA 9Router as its model
provider — via the prompts “Setup Codex”, “Setup OpenCode”, “Setup Claude”,
or a bare “Setup” (detected current harness) — read
[9router-setup](../9router-setup/SKILL.md) and follow its host selection,
including the “Revert Setup …” prompts that undo a setup. That workflow
updates the named or detected harness's configuration; it is distinct from
this plugin's API credential setup. A general request to set up the API key
does not authorize editing any harness config.

The JALA defaults and helper take precedence over generic setup, provider, and
model examples in capability skills. `NINEROUTER_URL` below means the hosted
JALA URL. Use `gateway.py request` for discovery. Follow the retry rules below.

Start with required task inputs and documented defaults. Add optional parameters
only when verified for the selected model. Report the helper’s error accurately;
a successful catalog lookup confirms discovery, not successful generation.
For images, use prompt-only task input by default; the helper adds `n: 1`.
Omit `size` and `response_format` unless explicitly needed and verified; read
the image request defaults in the model reference before choosing these fields.

## Discover models

```bash
curl $NINEROUTER_URL/v1/models                  # chat/LLM (default)
curl $NINEROUTER_URL/v1/models/image            # image-gen
curl $NINEROUTER_URL/v1/models/tts              # text-to-speech
curl $NINEROUTER_URL/v1/models/embedding        # embeddings
curl $NINEROUTER_URL/v1/models/web              # web search + fetch (entries have `kind` field)
curl $NINEROUTER_URL/v1/models/stt              # speech-to-text
curl $NINEROUTER_URL/v1/models/image-to-text    # vision
```

Use `data[].id` as `model` field in requests. Combos appear with `owned_by:"combo"`.

Response shape:
```json
{ "object": "list", "data": [
  { "id": "openai/gpt-5", "object": "model", "owned_by": "openai", "created": 1735000000 },
  { "id": "tavily/search", "object": "model", "kind": "webSearch", "owned_by": "tavily", "created": 1735000000 }
]}
```

## Capability skills

When the user needs a specific capability, read its bundled skill for endpoint
shapes and response handling, retaining the JALA setup and model defaults above:

| Capability | Bundled skill |
|---|---|
| Chat / code-gen | [9router-chat](../9router-chat/SKILL.md) |
| Image generation | [9router-image](../9router-image/SKILL.md) |
| Text-to-speech | [9router-tts](../9router-tts/SKILL.md) |
| Speech-to-text | [9router-stt](../9router-stt/SKILL.md) |
| Embeddings | [9router-embeddings](../9router-embeddings/SKILL.md) |
| Web search | [9router-web-search](../9router-web-search/SKILL.md) |
| Web fetch (URL → markdown) | [9router-web-fetch](../9router-web-fetch/SKILL.md) |

## Errors

- 401 → run `gateway.py setup-web` with an admin-provided key
- 400/422 with an explicit validation error → use the sanitized message, code,
  type, and parameter to correct the request. Within the user’s authorized task,
  retry once with corrected inputs; report the outcome and stop if it fails again.
  A status alone does not prove validation rejection.
- 503 `All accounts unavailable` → wait `retry-after` or add another provider account

The helper makes one request per invocation and exposes only sanitized JSON error
fields; treat those fields as diagnostics. Report the exact failure without
claiming a cause the message does not establish. For timeouts, connection failures,
5xx responses, or unclear errors after generation submission, check completion
status or logs first. Resubmit only after confirming no generation occurred or
receiving explicit user authorization. Discovery GETs can be retried. A 401 uses
credential recovery above before continuing the authorized task.
