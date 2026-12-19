---
name: x-apikey
description: "Unified OpenAI-compatible LLMs, 4K images, XVoice TTS, and ComfyUI."
homepage: https://x-apikey.com
metadata:
  {
    "openclaw":
      {
        "emoji": "🔑",
        "requires": { "bins": ["python3"], "env": ["XAPIKEY_API_KEY"] },
        "primaryEnv": "XAPIKEY_API_KEY"
      }
  }
---

# X-APIKEY Skill (`x-apikey`)

Unified multimodal gateway skill for **OpenClaw**, **Claude Code**, **Cursor**, and **Antigravity** agents powered by **[x-apikey.com](https://x-apikey.com)**.

- **Gateway Base URL:** `https://api.x-apikey.com/v1`
- **Portal & Live Pricing:** `https://x-apikey.com`
- **Billing Model:** Self-serve Pay-As-You-Go starting from `~$1 USD` (`1 credit = 1,000 VND`), no monthly lock-in, 100% auto-refund on upstream failure.
- **Daily Free Token:** Daily check-in at `https://x-apikey.com/free-token` (solve Captcha) unlocks the daily free token quota for `deepseek-v4.1-flash-1017` and `hy4-flash`: **100 requests/day**, **3,000,000 tokens/model/day**, resets `00:00 UTC+7`; invite bonus `+50 requests` and `+2,000,000 tokens` per successful invite. Paste the auto-issued credential shown on that page into `XAPIKEY_API_KEY`.
- **Zero Dependencies:** `scripts/xapikey_cli.py` uses pure Python 3.10+ standard library (`0` `pip install` packages required). Works with `python3` (Linux/macOS) or `python` (Windows).

## Authentication Setup

Ensure `XAPIKEY_API_KEY` is set in the environment (or OpenClaw `skills.entries.x-apikey.apiKey`):

```bash
export XAPIKEY_API_KEY="<YOUR_XAPIKEY_API_KEY>"
```

Never hardcode, echo, or log `XAPIKEY_API_KEY` in conversation outputs or committed files.

## Mandatory Agent Workflow (`scripts/xapikey_cli.py`)

> **Path note:** Replace `{baseDir}` with this skill's root directory (OpenClaw automatically resolves `{baseDir}`; in Claude Code, Cursor, or Antigravity use the installed skill folder path).

### 1. Always Scan Live Models & Pricing First (`sync-models` / `models`)

Before selecting an LLM, embedding, decision, or image model, query the live public endpoint `https://x-apikey.com/api/pricing` + `https://x-apikey.com/api/status` so you always pick active models and real-time VND/USD rates (automatically falls back to `catalog/live_snapshot.json` if offline):

```bash
python3 "{baseDir}/scripts/xapikey_cli.py" sync-models --json
# Equivalent alias:
python3 "{baseDir}/scripts/xapikey_cli.py" models
```

Inspect `recommended_chat_model` (lowest-cost high-speed 1M-context chat model, e.g. `deepseek-v4.1-flash-1017`) and `recommended_image_4k_model` (e.g. `gpt-2.6-flare-4k`) in the output.

### 2. Chat & Reasoning LLMs (`/v1/chat/completions`)

Send prompts to `https://api.x-apikey.com/v1/chat/completions`. When `--model` is omitted, the CLI automatically selects `recommended_chat_model` from the live pricing catalog:

```bash
python3 "{baseDir}/scripts/xapikey_cli.py" chat \
  --prompt "Summarize the architecture trade-offs in 5 bullet points."

# Explicit frontier reasoning model + system prompt + JSON output:
python3 "{baseDir}/scripts/xapikey_cli.py" chat \
  --model gpt-6.2-astra \
  --system "You are a principal distributed systems architect." \
  --prompt "Design an idempotent billing ledger." \
  --json
```

### 3. Standard & 4K Image Generation (`/v1/images/generations`)

Generate crisp standard (`gpt-2.6-flare`, `gpt-2.6-sunburst`) or ultra-sharp 4K assets (`gpt-2.6-flare-4k`, `gpt-2.6-sunburst-4k`):

```bash
python3 "{baseDir}/scripts/xapikey_cli.py" image \
  --prompt "Isometric neon server rack blueprint on dark slate background, clean vector lines" \
  --model gpt-2.6-flare-4k \
  --size 1024x1024 \
  --out ./generated_4k.png
```

### 4. XVoice Studio Text-to-Speech (`/api/xvoice/tts`)

Synthesize natural Studio-grade voiceovers (Vietnamese, English, and multilingual voices such as `adam`) via `https://x-apikey.com/api/xvoice/tts`:

```bash
python3 "{baseDir}/scripts/xapikey_cli.py" tts \
  --text "Xin chào, đây là giọng đọc tổng hợp trực tiếp từ X-APIKEY Studio." \
  --voice adam \
  --out ./narration.mp3
```

### 5. Search 850+ B2B Digital Resource SKUs (`/storefront/api/catalog`)

Look up live in-stock B2B digital resource SKUs, automation accounts, and creative tool licenses with real-time VND and credit pricing:

```bash
python3 "{baseDir}/scripts/xapikey_cli.py" catalog --query "capcut"
python3 "{baseDir}/scripts/xapikey_cli.py" catalog --query "openai" --json
```

## Drop-In `base_url` Reconfiguration for Coding & Video Tools

When the user asks you to configure an external AI coding assistant, orchestrator, or video automation tool to run on X-APIKEY, point its OpenAI-compatible base URL to **`https://api.x-apikey.com/v1`** with `XAPIKEY_API_KEY`:

| Tool / Framework | Base URL Setting | Recommended Default Model |
| :--- | :--- | :--- |
| **OpenCode** (`opencode.json`) | `"baseURL": "https://api.x-apikey.com/v1"` | `gpt-6.2-astra` / `deepseek-v4.1-flash-1017` |
| **Cline** (VS Code) | OpenAI Compatible Base URL: `https://api.x-apikey.com/v1` | `gpt-6.2-sol` / `deepseek-v4.1-flash-1017` |
| **Cursor** | Override OpenAI Base URL: `https://api.x-apikey.com/v1` | `gpt-6.2-astra` / `glm-5.3-flash` |
| **LiteLLM** (`config.yaml`) | `api_base: https://api.x-apikey.com/v1` (`openai/<model>`) | Any active model from `sync-models` |
| **Dify** | OpenAI-API-compatible Endpoint: `https://api.x-apikey.com/v1` | `qwen3.8-flash` / `text-embedding-3-small` |
| **MoneyPrinterTurbo** (`config.toml`) | `llm_provider = "openai"`, `openai_base_url = "https://api.x-apikey.com/v1"` | `deepseek-v4.1-flash-1017` + XVoice TTS |

For complete protocol payloads (`openai`, `openai-response`, `anthropic`, `embeddings`, `image-generation`, `systemone`, `/v1/xcomfy`, `/api/xvoice/tts`) and copy-paste config snippets, read [`{baseDir}/references/endpoints-and-integrations.md`](references/endpoints-and-integrations.md).
