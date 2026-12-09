# 🔑 openclaw-x-apikey — OpenClaw & AI Coding Agent Skill for X-APIKEY

[![Sync Live X-APIKEY Catalog](https://github.com/thieuhoangviet/openclaw-x-apikey/actions/workflows/sync-live-catalog.yml/badge.svg)](https://github.com/thieuhoangviet/openclaw-x-apikey/actions/workflows/sync-live-catalog.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+ Pure Stdlib](https://img.shields.io/badge/Python-3.10%2B%20Stdlib-3776AB.svg)](scripts/xapikey_cli.py)
[![Portal](https://img.shields.io/badge/Gateway-x--apikey.com-0F172A.svg)](https://x-apikey.com)

**English** | [Tiếng Việt](#-tiếng-việt-hướng-dẫn--tích-hợp)

Official-spec **OpenClaw Skill (`SKILL.md`)** and zero-dependency multimodal CLI for **[X-APIKEY (x-apikey.com)](https://x-apikey.com)** — compatible out of the box with **OpenClaw / ClawHub**, **Claude Code**, **Antigravity**, and **Cursor**.

With **one `XAPIKEY_API_KEY`**, your AI agents get unified access to:
1. **OpenAI / Anthropic / Responses-Compatible LLMs** (`https://api.x-apikey.com/v1`) — 1M-context reasoning & coding models (`deepseek-v4.1-flash-1017`, `gpt-6.2-astra`, `gpt-6.2-sol`, `glm-5.3-flash`, `qwen3.8-flash`, `minimax-m3.1-flash`) plus vector embeddings and `systemone` decision models.
2. **Standard & Ultra-Sharp 4K Image Generation** — `gpt-2.6-flare-4k` and `gpt-2.6-sunburst-4k` via `/v1/images/generations`.
3. **XVoice Studio Audio (`https://x-apikey.com/api/xvoice/tts`)** — Natural multilingual & Vietnamese Studio Text-to-Speech (`tts`), Speech-to-Text (`stt`, `stt_realtime`), dubbing, voice design, and sound effects (`sfx`).
4. **ComfyUI Cloud Execution Proxy** — `/v1/xcomfy` cloud workflow execution without local GPU setup.
5. **850+ B2B Digital Resource SKUs** — Real-time searchable catalog from `/storefront/api/catalog`.

> **Transparent Billing Policy:** Self-serve **Pay-As-You-Go** starting from **`~$1 USD`** (`1 credit = 1,000 VND`), **no monthly lock-in**, and **100% auto-refund on upstream failure**. Manage keys and balance directly at **[https://x-apikey.com](https://x-apikey.com)**.

---

## 🚀 Quick Install Across Agent Platforms

No `pip install` or virtual environment needed — `scripts/xapikey_cli.py` runs on pure Python 3.10+ standard library.

### 1. OpenClaw / ClawHub (`~/.openclaw/skills/x-apikey`)

```bash
git clone https://github.com/thieuhoangviet/openclaw-x-apikey.git ~/.openclaw/skills/x-apikey
```

Or install via ClawHub CLI once indexed:

```bash
clawhub install x-apikey
```

Configure your key in `~/.openclaw/openclaw.json` (or export `XAPIKEY_API_KEY` in your shell):

```json
{
  "skills": {
    "entries": {
      "x-apikey": {
        "enabled": true,
        "apiKey": "<YOUR_XAPIKEY_API_KEY>"
      }
    }
  }
}
```

### 2. Claude Code (`~/.claude/skills/x-apikey`)

```bash
git clone https://github.com/thieuhoangviet/openclaw-x-apikey.git ~/.claude/skills/x-apikey
export XAPIKEY_API_KEY="<YOUR_XAPIKEY_API_KEY>"
```

### 3. Antigravity (`~/.gemini/config/skills/x-apikey`)

```bash
git clone https://github.com/thieuhoangviet/openclaw-x-apikey.git ~/.gemini/config/skills/x-apikey
export XAPIKEY_API_KEY="<YOUR_XAPIKEY_API_KEY>"
```

### 4. Cursor IDE (`.cursor/skills/x-apikey` or Global Base URL)

```bash
git clone https://github.com/thieuhoangviet/openclaw-x-apikey.git .cursor/skills/x-apikey
```

You can also route Cursor's native chat/composer directly through X-APIKEY: set **Override OpenAI Base URL** to `https://api.x-apikey.com/v1` and paste `<YOUR_XAPIKEY_API_KEY>`.

---

## 🛠️ CLI Usage (`scripts/xapikey_cli.py`)

```bash
# 1. Scan live active models & real-time VND/USD pricing (no API key required)
python3 scripts/xapikey_cli.py models
python3 scripts/xapikey_cli.py sync-models --json

# 2. Chat / Reasoning LLM (auto-selects lowest-cost live recommended_chat_model)
python3 scripts/xapikey_cli.py chat --prompt "Design an event-driven retry queue in Go."
python3 scripts/xapikey_cli.py chat --model gpt-6.2-astra --prompt "Audit this SQL schema." --json

# 3. 4K Image Generation
python3 scripts/xapikey_cli.py image \
  --prompt "Futuristic minimalist hardware lab, architectural lighting, 4K detail" \
  --model gpt-2.6-flare-4k \
  --out ./studio_4k.png

# 4. XVoice Studio Text-to-Speech (MP3)
python3 scripts/xapikey_cli.py tts \
  --text "Automated voiceover synthesized via X-APIKEY Studio." \
  --voice adam \
  --out ./voiceover.mp3

# 5. Search 850+ B2B Digital Resource SKUs
python3 scripts/xapikey_cli.py catalog --query "capcut"
```

---

## 🎬 1-Key Video Automation Hook for MoneyPrinterTurbo

Running **[MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo)** for automated short-form video production (TikTok / Reels / Shorts)? Instead of juggling separate billing accounts for LLM scriptwriting, 4K visual assets, and natural Vietnamese/English voiceovers, connect **one Pay-As-You-Go `XAPIKEY_API_KEY`**:

```toml
# MoneyPrinterTurbo config.toml
[app]
llm_provider = "openai"
openai_api_key = "<YOUR_XAPIKEY_API_KEY>"
openai_base_url = "https://api.x-apikey.com/v1"
openai_model_name = "deepseek-v4.1-flash-1017"
```

Combine `deepseek-v4.1-flash-1017` (`~$0.0144 / 1M` input tokens) for viral script generation, `gpt-2.6-flare-4k` (`~$0.0073 / image`) for crisp scene visuals, and `xapikey_cli.py tts` (`XVoice Studio`) for expressive narration — all metered transparently from a single balance starting at `~$1 USD`.

See [`references/endpoints-and-integrations.md`](references/endpoints-and-integrations.md) for copy-paste configs covering **OpenCode**, **Cline**, **Cursor**, **LiteLLM**, **Dify**, **n8n**, and **MoneyPrinterTurbo**.

---

## 📊 Live X-APIKEY Model & Pricing Catalog

> Auto-synchronized every 6 hours via [`.github/workflows/sync-live-catalog.yml`](.github/workflows/sync-live-catalog.yml) directly from `https://x-apikey.com/api/pricing` and `https://x-apikey.com/api/status`.

<!-- LIVE_XAPIKEY_CATALOG_START -->
**Live Sync (UTC):** `2026-12-09T01:48:47Z` · **Gateway Base URL:** `https://api.x-apikey.com/v1`  
**Billing Policy:** Self-serve Pay-As-You-Go starting from ~$1 USD (1 credit = 1,000 VND), no monthly lock-in, 100% auto-refund on upstream failure.  
**Exchange Reference:** `1 credit = 1,000 VND` · `1 USD ≈ 26,000 VND`

### Active Token-Metered Models (Chat / Embedding / Decision)

| Model ID | Category | Vendor | Context | Input ($/1M) | Output ($/1M) | Cache Read ($/1M) | Input (VND/1M) | Output (VND/1M) |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `deepseek-v4.1-flash-1017` | chat | DeepSeek | 1,048,576 | $0.0144 | $0.0576 | $0.0048 | 374 | 1,498 |
| `glm-5.3-flash` | chat | Zhipu | 1,048,576 | $0.0194 | $0.0972 | $0.0097 | 505 | 2,527 |
| `gpt-6-astra` | chat | OpenAI | 1,048,576 | $0.2700 | $1.3500 | $0.0675 | 7,020 | 35,100 |
| `gpt-6-luna` | chat | OpenAI | 1,048,576 | $0.0150 | $0.0750 | $0.0038 | 390 | 1,950 |
| `gpt-6.1-sol` | chat | OpenAI | 1,048,576 | $0.0900 | $0.4500 | $0.0225 | 2,340 | 11,700 |
| `gpt-6.1-terra` | chat | OpenAI | 1,048,576 | $0.0450 | $0.2250 | $0.0113 | 1,170 | 5,850 |
| `gpt-6.2-astra` | chat | OpenAI | 1,048,576 | $0.2250 | $1.1250 | $0.0563 | 5,850 | 29,250 |
| `gpt-6.2-sol` | chat | OpenAI | 1,048,576 | $0.0900 | $0.4500 | $0.0225 | 2,340 | 11,700 |
| `hy4-flash` | chat | Tencent | 1,048,576 | $0.0150 | $0.0900 | $0.0060 | 390 | 2,340 |
| `jev-1.13` | decision | Jev | 64,000 | $0.0420 | $0.0000 | $0.0000 | 1,092 | 0 |
| `jev-1.14` | decision | Jev | 64,000 | $0.0420 | $0.0000 | $0.0000 | 1,092 | 0 |
| `minimax-m3.1-flash` | chat | MiniMax | 1,048,576 | $0.0180 | $0.0900 | $0.0090 | 468 | 2,340 |
| `qwen3.8-flash` | chat | Alibaba | 1,048,576 | $0.0174 | $0.0870 | $0.0087 | 452 | 2,262 |
| `text-embedding-3-large` | embedding | OpenAI | 8,192 | $0.1000 | $0.0000 | $0.0000 | 2,600 | 0 |
| `text-embedding-3-small` | embedding | OpenAI | 8,192 | $0.0130 | $0.0000 | $0.0000 | 338 | 0 |

### Active Per-Request Image Models

| Model ID | Vendor | 4K | Price ($/req) | Price (VND/req) |
| :--- | :--- | :---: | ---: | ---: |
| `gpt-2.6-flare` | OpenAI | Standard | $0.0035 | 90 |
| `gpt-2.6-flare-4k` | OpenAI | Yes | $0.0073 | 190 |
| `gpt-2.6-sunburst` | OpenAI | Standard | $0.0042 | 110 |
| `gpt-2.6-sunburst-4k` | OpenAI | Yes | $0.0081 | 210 |

### Unified Multimodal Capabilities

- **Total Active Models:** `19` (Recommended low-cost chat: `deepseek-v4.1-flash-1017`, 4K image: `gpt-2.6-flare-4k`)
- **XVoice Studio (`studio` tier):** `6.32 VND/credit` at `https://x-apikey.com/api/xvoice/tts` — enabled: `dialogue`, `dubbing`, `history`, `isolator`, `ivc`, `pronunciation_dictionaries`, `sfx`, `sts`, `stt`, `stt_realtime`, `tts`, `voice_changer`, `voice_design`, `voices`
- **ComfyUI Cloud Proxy:** `https://api.x-apikey.com/v1/xcomfy` (`0` workflow bundles)
- **Digital Storefront:** `881` active SKUs across `37` categories
<!-- LIVE_XAPIKEY_CATALOG_END -->

---

## 🇻🇳 Tiếng Việt — Hướng Dẫn & Tích Hợp

**`openclaw-x-apikey`** là bộ Skill chuẩn `SKILL.md` kiêm CLI đa phương thức thuần Python stdlib (không cần cài thêm thư viện ngoài) kết nối trực tiếp tới cổng **[X-APIKEY (x-apikey.com)](https://x-apikey.com)** cho **OpenClaw / ClawHub**, **Claude Code**, **Antigravity**, và **Cursor**.

### Điểm nổi bật

- **Một API Key cho toàn bộ pipeline AI:**
  - **LLM & Coding (`https://api.x-apikey.com/v1`):** Tương thích chuẩn OpenAI (`/v1/chat/completions`, `/v1/responses`), Anthropic (`/v1/messages`) và Embeddings (`/v1/embeddings`) với các model 1M context tốc độ cao (`deepseek-v4.1-flash-1017`, `gpt-6.2-astra`, `gpt-6.2-sol`, `glm-5.3-flash`, `qwen3.8-flash`).
  - **Sinh ảnh chuẩn & 4K (`/v1/images/generations`):** Tạo ảnh sắc nét với `gpt-2.6-flare-4k` và `gpt-2.6-sunburst-4k`.
  - **XVoice Studio (`https://x-apikey.com/api/xvoice/tts`):** Tổng hợp giọng đọc Studio tiếng Việt & đa ngôn ngữ tự nhiên (`tts`), nhận dạng giọng nói (`stt`), lồng tiếng (`dubbing`) và hiệu ứng âm thanh (`sfx`).
  - **ComfyUI Cloud Proxy (`/v1/xcomfy`) & Kho 850+ SKU tài nguyên số B2B (`/storefront/api/catalog`).**
- **Chính sách thanh toán minh bạch:** Tự phục vụ **Pay-As-You-Go (dùng bao nhiêu trả bấy nhiêu)** nạp chỉ từ **`~$1 USD`** (`1 credit = 1,000 VND`), **không khóa gói thuê bao tháng**, **hoàn tiền tự động 100% nếu lỗi từ phía upstream**.
- **Tự động cập nhật mỗi 6 giờ:** GitHub Actions định kỳ quét danh sách model và bảng giá thực tế từ `x-apikey.com` để tài liệu và `catalog/live_snapshot.json` luôn khớp thực tế.

### Mồi tích hợp 1-Key cho MoneyPrinterTurbo & Công cụ AI Coding

- **MoneyPrinterTurbo:** Chỉ cần đặt `llm_provider = "openai"`, `openai_base_url = "https://api.x-apikey.com/v1"` và `openai_model_name = "deepseek-v4.1-flash-1017"` trong `config.toml`, kết hợp `xapikey_cli.py tts` và `xapikey_cli.py image` để vận hành trọn gói kịch bản + hình minh họa 4K + giọng đọc Studio tiếng Việt trên cùng một số dư duy nhất.
- **OpenCode / Cline / Cursor / LiteLLM / Dify / n8n:** Đổi `base_url` sang `https://api.x-apikey.com/v1` theo mẫu cấu hình chi tiết trong [`references/endpoints-and-integrations.md`](references/endpoints-and-integrations.md).

---

## 📁 Repository Structure

```text
openclaw-x-apikey/
├── SKILL.md                                 # OpenClaw / Claude Code / Antigravity / Cursor skill spec
├── README.md                                # Bilingual EN/VI guide + auto-updated live catalog table
├── LICENSE                                  # MIT License
├── catalog/
│   └── live_snapshot.json                   # Live normalized snapshot from x-apikey.com public APIs
├── references/
│   └── endpoints-and-integrations.md        # Protocol specs & configs (MoneyPrinterTurbo, OpenCode, Cursor, Cline, LiteLLM, n8n)
├── scripts/
│   ├── xapikey_cli.py                       # Pure-stdlib multimodal CLI (models, chat, image, tts, catalog)
│   └── sync_live_catalog.py                 # Pure-stdlib 7-endpoint live catalog scanner & Policy Guard
└── .github/
    └── workflows/
        └── sync-live-catalog.yml            # 6-hour scheduled live catalog sync & auto-commit
```

## 📄 License

Released under the [MIT License](LICENSE).
