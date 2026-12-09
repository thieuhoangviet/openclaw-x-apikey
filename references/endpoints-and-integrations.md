# X-APIKEY Endpoints & Tool Integrations Reference

Complete protocol reference for **[x-apikey.com](https://x-apikey.com)** (`https://api.x-apikey.com/v1`).

- **Billing Policy:** Self-serve Pay-As-You-Go starting from `~$1 USD` (`1 credit = 1,000 VND`), no monthly lock-in, 100% auto-refund on upstream failure.
- **Live Public Discovery (No Key Required):**
  - `GET https://x-apikey.com/api/pricing` — Real-time active models, endpoint capabilities, and VND/million-token or VND/call rates.
  - `GET https://x-apikey.com/api/status` — Live USD/VND and USDT/VND exchange rates.
  - `GET https://x-apikey.com/api/xvoice/capabilities` — Enabled XVoice Studio audio features and credit conversion rate.
  - `GET https://x-apikey.com/storefront/api/catalog` — 850+ in-stock B2B digital resource SKUs.

---

## 1. Unified Endpoint Protocols

Every model returned by `https://x-apikey.com/api/pricing` exposes `supported_endpoint_types` and `supported_endpoints`. Authenticate all gateway calls with `Authorization: Bearer <YOUR_XAPIKEY_API_KEY>` (or `x-api-key` for Anthropic-native clients).

### 1.1 `openai` — Chat Completions (`POST https://api.x-apikey.com/v1/chat/completions`)

Standard OpenAI Chat Completions protocol supporting streaming (`stream: true`), tool/function calling, structured JSON outputs, and prompt cache read discounts.

```bash
curl -sS https://api.x-apikey.com/v1/chat/completions \
  -H "Authorization: Bearer $XAPIKEY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "deepseek-v4.1-flash-1017",
    "messages": [
      {"role": "system", "content": "You are a concise engineering assistant."},
      {"role": "user", "content": "Explain idempotent webhook retries."}
    ],
    "temperature": 0.2
  }'
```

### 1.2 `openai-response` — OpenAI Responses API (`POST https://api.x-apikey.com/v1/responses`)

Next-generation stateful/stateless Responses API supported by modern coding agents (Codex CLI, OpenCode, OpenAI Agents SDK).

```bash
curl -sS https://api.x-apikey.com/v1/responses \
  -H "Authorization: Bearer $XAPIKEY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-6.2-astra",
    "input": "Generate a deterministic cron expression for every 6 hours at minute 45."
  }'
```

### 1.3 `anthropic` — Anthropic Messages API (`POST https://api.x-apikey.com/v1/messages`)

Native Anthropic Messages wire format (`x-api-key` or `Authorization: Bearer`, plus `anthropic-version: 2023-06-01`). Allows Claude-native SDKs and CLI tools to route directly through X-APIKEY models.

```bash
curl -sS https://api.x-apikey.com/v1/messages \
  -H "x-api-key: $XAPIKEY_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-6.2-sol",
    "max_tokens": 1024,
    "messages": [
      {"role": "user", "content": "Write a minimal Python asyncio rate limiter."}
    ]
  }'
```

### 1.4 `embeddings` — Vector Embeddings (`POST https://api.x-apikey.com/v1/embeddings`)

High-throughput embeddings for RAG, semantic code search, and knowledge bases (`text-embedding-3-small`, `text-embedding-3-large`).

```bash
curl -sS https://api.x-apikey.com/v1/embeddings \
  -H "Authorization: Bearer $XAPIKEY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "text-embedding-3-small",
    "input": ["Unified OpenAI-compatible gateway", "Studio Vietnamese TTS"]
  }'
```

### 1.5 `image-generation` — Standard & 4K Image Generation (`POST https://api.x-apikey.com/v1/images/generations` & `/v1/images/edits`)

Per-request metered image synthesis (`quota_type = 1`), supporting standard (`gpt-2.6-flare`, `gpt-2.6-sunburst`) and 4K (`gpt-2.6-flare-4k`, `gpt-2.6-sunburst-4k`) models. Returns `data[0].b64_json` or `data[0].url`.

```bash
curl -sS https://api.x-apikey.com/v1/images/generations \
  -H "Authorization: Bearer $XAPIKEY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-2.6-flare-4k",
    "prompt": "Minimalist architectural studio desk with warm rim lighting, 4K render",
    "n": 1,
    "size": "1024x1024"
  }'
```

### 1.6 `systemone` — Decision & Automated Routing Models (`jev-1.13`, `jev-1.14`)

Models advertising `systemone` in `supported_endpoint_types` (`category: "decision"`) specialize in fast structured classification, policy routing, and deterministic decision trees over massive contexts (`200K+` tokens). Query `sync-models --json` to inspect active `systemone` models and supported paths.

### 1.7 `/v1/xcomfy` — ComfyUI Cloud Execution Proxy (`https://api.x-apikey.com/v1/xcomfy`)

Managed ComfyUI cloud execution proxy allowing local ComfyUI custom nodes (`ComfyUI-XAPIKEY`) and headless pipelines to dispatch node graphs and multimodal generation workflows using the same `XAPIKEY_API_KEY` balance without provisioning dedicated GPUs.

### 1.8 `/api/xvoice/tts` — XVoice Studio Audio Engine (`POST https://x-apikey.com/api/xvoice/tts`)

Studio-tier speech synthesis (`tts`), speech-to-text (`stt`, `stt_realtime`), dialogue, dubbing, voice design, and sound effects (`sfx`).

```bash
curl -sS https://x-apikey.com/api/xvoice/tts \
  -H "Authorization: Bearer $XAPIKEY_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Origin: https://x-apikey.com" \
  -H "Referer: https://x-apikey.com/xvoice" \
  -d '{
    "text": "Hệ thống tự động hóa video ngắn bằng một khóa API duy nhất.",
    "voice": "adam"
  }'
```

Response JSON returns `{"success": true, "data": {"audio_base64": "..."}}` (base64 MP3 payload). Use `python3 scripts/xapikey_cli.py tts --text "..." --voice adam --out voice.mp3` to decode and save directly to disk.

---

## 2. Copy-Paste Integration Configurations

### 2.1 MoneyPrinterTurbo (1-Key Script + Visuals + Voiceover Pipeline)

**MoneyPrinterTurbo** users can run script generation, keyword extraction, 4K scene illustrations, and Studio voiceovers off a single Pay-As-You-Go `XAPIKEY_API_KEY` balance.

In `config.toml`:

```toml
[app]
llm_provider = "openai"
openai_api_key = "<YOUR_XAPIKEY_API_KEY>"
openai_base_url = "https://api.x-apikey.com/v1"
openai_model_name = "deepseek-v4.1-flash-1017"
```

For custom narration clips before compositing in MoneyPrinterTurbo, call XVoice Studio directly:

```bash
python3 scripts/xapikey_cli.py tts \
  --text "3 nguyên tắc tối ưu chi phí AI cho đội ngũ sản xuất nội dung." \
  --voice adam \
  --out ./storage/tasks/narration.mp3
```

### 2.2 OpenCode (`opencode.json`)

Add `x-apikey` as a custom `@ai-sdk/openai-compatible` provider in `~/.config/opencode/opencode.json` (or project `opencode.json`):

```json
{
  "$schema": "https://opencode.ai/config.json",
  "provider": {
    "x-apikey": {
      "npm": "@ai-sdk/openai-compatible",
      "name": "X-APIKEY",
      "options": {
        "baseURL": "https://api.x-apikey.com/v1",
        "apiKey": "{env:XAPIKEY_API_KEY}"
      },
      "models": {
        "deepseek-v4.1-flash-1017": {
          "name": "DeepSeek V4.1 Flash (1M ctx)"
        },
        "gpt-6.2-astra": {
          "name": "GPT-6.2 Astra (1M ctx)"
        },
        "gpt-6.2-sol": {
          "name": "GPT-6.2 Sol (1M ctx)"
        }
      }
    }
  }
}
```

### 2.3 Cursor IDE

1. Open **Cursor Settings → Models**.
2. Toggle **OpenAI API Key** ON and paste `<YOUR_XAPIKEY_API_KEY>`.
3. Toggle **Override OpenAI Base URL** ON and set:
   ```text
   https://api.x-apikey.com/v1
   ```
4. Add custom model IDs from `python3 scripts/xapikey_cli.py sync-models` (e.g. `gpt-6.2-astra`, `gpt-6.2-sol`, `deepseek-v4.1-flash-1017`, `glm-5.3-flash`).

### 2.4 Cline (VS Code Extension)

1. Open **Cline Settings → API Provider** and select **OpenAI Compatible**.
2. Set **Base URL**: `https://api.x-apikey.com/v1`
3. Set **API Key**: `<YOUR_XAPIKEY_API_KEY>`
4. Set **Model ID**: `deepseek-v4.1-flash-1017` (fast daily coding) or `gpt-6.2-astra` (complex multi-file architecture).

### 2.5 LiteLLM Proxy (`config.yaml`)

```yaml
model_list:
  - model_name: xapikey-fast
    litellm_params:
      model: openai/deepseek-v4.1-flash-1017
      api_base: https://api.x-apikey.com/v1
      api_key: os.environ/XAPIKEY_API_KEY

  - model_name: xapikey-flagship
    litellm_params:
      model: openai/gpt-6.2-astra
      api_base: https://api.x-apikey.com/v1
      api_key: os.environ/XAPIKEY_API_KEY

  - model_name: xapikey-embed
    litellm_params:
      model: openai/text-embedding-3-small
      api_base: https://api.x-apikey.com/v1
      api_key: os.environ/XAPIKEY_API_KEY
```

### 2.6 n8n Workflow Automation (OpenAI Credential & HTTP Request Node)

- **n8n AI Agent / OpenAI Chat Model Node:**
  - Create an **OpenAI API** credential.
  - **API Key:** `<YOUR_XAPIKEY_API_KEY>`
  - **Base URL:** `https://api.x-apikey.com/v1`
  - **Model:** `deepseek-v4.1-flash-1017` or `qwen3.8-flash`
- **n8n HTTP Request Node (4K Images or XVoice TTS):**
  - **4K Image:** `POST https://api.x-apikey.com/v1/images/generations` with Bearer Auth and JSON body `{"model": "gpt-2.6-flare-4k", "prompt": "{{ $json.prompt }}", "size": "1024x1024"}`.
  - **XVoice TTS:** `POST https://x-apikey.com/api/xvoice/tts` with Bearer Auth, `Origin: https://x-apikey.com`, and JSON body `{"text": "{{ $json.script }}", "voice": "adam"}`.

### 2.7 Dify

1. Go to **Settings → Model Providers → OpenAI-API-compatible**.
2. **API Endpoint URL:** `https://api.x-apikey.com/v1`
3. **API Key:** `<YOUR_XAPIKEY_API_KEY>`
4. Register LLM (`deepseek-v4.1-flash-1017`, `gpt-6.2-astra`) and Text Embedding (`text-embedding-3-small`, context `8192`).
