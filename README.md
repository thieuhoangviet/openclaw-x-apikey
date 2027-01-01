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

> **Daily Free Token:** Daily check-in at **[https://x-apikey.com/free-token](https://x-apikey.com/free-token)** (solve Captcha) unlocks the daily free token quota for `deepseek-v4.1-flash-1017` and `hy4-flash` — **100 requests/day**, **3,000,000 tokens/model/day** (resets `00:00 UTC+7`); invite friends for `+50 requests` and `+2,000,000 tokens` per successful invite. Use the auto-issued free-tier credential (`XAPIKEY_API_KEY`) displayed on that page against `https://api.x-apikey.com/v1`.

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
**Live Sync (UTC):** `2027-01-01T21:25:22Z` · **Gateway Base URL:** `https://api.x-apikey.com/v1`  
**Billing Policy:** Self-serve Pay-As-You-Go starting from ~$1 USD (1 credit = 1,000 VND), no monthly lock-in, 100% auto-refund on upstream failure.  
**Exchange Reference:** `1 credit = 1,000 VND` · `1 USD ≈ 26,000 VND`  
**Daily Free Token:** Daily check-in at https://x-apikey.com/free-token unlocks quota for `deepseek-v4.1-flash-1017` & `hy4-flash` (100 requests/day, 3,000,000 tokens/model/day, resets 00:00 UTC+7; invite bonus +50 requests and +2,000,000 tokens per successful invite).

### Active Token-Metered Models (Chat / Embedding / Decision)

| Model ID | Category | Vendor | Context | Input ($/1M) | Output ($/1M) | Cache Read ($/1M) | Input (VND/1M) | Output (VND/1M) |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `deepseek-v4-pro` | chat | DeepSeek | 1,048,576 | $0.3300 | $0.9900 | $0.0110 | 8,580 | 25,740 |
| `deepseek-v4-pro-0813` | chat | DeepSeek | 1,048,576 | $0.3300 | $0.9900 | $0.0110 | 8,580 | 25,740 |
| `deepseek-v4.1-flash-1017` | chat | DeepSeek | 1,048,576 | $0.0300 | $0.1200 | $0.0006 | 780 | 3,120 |
| `deepseek-v4.1-flash-1214` | chat | DeepSeek | 1,048,576 | $0.0300 | $0.1200 | $0.0006 | 780 | 3,120 |
| `deepseek-v4.1-flash-1214-jb` | chat | DeepSeek | 1,048,576 | $0.0360 | $0.1440 | $0.0007 | 936 | 3,744 |
| `deepseek-v4.1-flash-1214-uncensored` | chat | DeepSeek | 1,048,576 | $0.3000 | $1.2000 | $0.0060 | 7,800 | 31,200 |
| `deepseek-v4.1-flash-uncensored` | chat | DeepSeek | 1,048,576 | $0.4400 | $1.3200 | $0.0140 | 11,440 | 34,320 |
| `glm-5.3` | chat | Zhipu | 1,048,576 | $0.2800 | $0.8800 | $0.0520 | 7,280 | 22,880 |
| `glm-5.3-flash` | chat | Zhipu | 1,048,576 | $0.0450 | $0.1800 | $0.0090 | 1,170 | 4,680 |
| `glm-5.3-flash-jb` | chat | Unknown | 1,048,576 | $0.0450 | $0.1800 | $0.0090 | 1,170 | 4,680 |
| `glm-5.4` | chat | Zhipu | 1,048,576 | $0.3500 | $1.1000 | $0.0650 | 9,100 | 28,600 |
| `glm-5.4-jb` | chat | Unknown | 1,048,576 | $0.3500 | $1.1000 | $0.0650 | 9,100 | 28,600 |
| `gpt-6-astra` | chat | OpenAI | 1,048,576 | $0.4000 | $2.0000 | $0.0400 | 10,400 | 52,000 |
| `gpt-6-luna` | chat | OpenAI | 1,048,576 | $0.0200 | $0.1000 | $0.0020 | 520 | 2,600 |
| `gpt-6.1-sol` | chat | OpenAI | 1,048,576 | $0.1200 | $0.6000 | $0.0060 | 3,120 | 15,600 |
| `gpt-6.1-sol-jb` | chat | OpenAI | 1,048,576 | $0.1300 | $0.6500 | $0.0065 | 3,380 | 16,900 |
| `gpt-6.1-terra` | chat | OpenAI | 1,048,576 | $0.0600 | $0.3000 | $0.0030 | 1,560 | 7,800 |
| `gpt-6.2-astra` | chat | OpenAI | 1,048,576 | $0.3200 | $1.6000 | $0.0160 | 8,320 | 41,600 |
| `gpt-6.2-sol` | chat | OpenAI | 1,048,576 | $0.1200 | $0.6000 | $0.0060 | 3,120 | 15,600 |
| `gpt-6.3-astra` | chat | OpenAI | 1,048,576 | $0.3200 | $1.6000 | $0.0160 | 8,320 | 41,600 |
| `gpt-6.3-astra-jb` | chat | OpenAI | 1,048,576 | $0.3500 | $1.7600 | $0.0176 | 9,100 | 45,760 |
| `grok-video-3-720p` | chat | Anthropic | 8,000 | $0.1000 | $0.1000 | $0.1000 | 2,600 | 2,600 |
| `jev-1.13` | decision | Jev | 64,000 | $0.0420 | $0.0000 | $0.0000 | 1,092 | 0 |
| `jev-1.14` | decision | Jev | 64,000 | $0.0420 | $0.0000 | $0.0000 | 1,092 | 0 |
| `jev-1.16` | chat | Unknown | - | $0.0420 | $0.0000 | $0.0000 | 1,092 | 0 |
| `kimi-k3.1-pro` | chat | Moonshot | 1,048,576 | $0.6000 | $3.0000 | $0.0600 | 15,600 | 78,000 |
| `kimi-k3.2-flash` | chat | Unknown | 1,048,576 | $0.0900 | $0.3600 | $0.0018 | 2,340 | 9,360 |
| `kling-o1-1080p` | chat | Anthropic | 8,000 | $0.1400 | $0.1400 | $0.1400 | 3,640 | 3,640 |
| `kling-v3.0-pro-1080p` | chat | Anthropic | 8,000 | $0.3692 | $0.3692 | $0.3692 | 9,600 | 9,600 |
| `lipsync-studio-1080p` | chat | Anthropic | 8,000 | $0.1600 | $0.1600 | $0.1600 | 4,160 | 4,160 |
| `lipsync-studio-960p` | chat | Anthropic | 8,000 | $0.1600 | $0.1600 | $0.1600 | 4,160 | 4,160 |
| `ltx-2.3-1080p` | chat | Anthropic | 8,000 | $0.2080 | $0.2080 | $0.2080 | 5,408 | 5,408 |
| `magi-2-1080p` | chat | Anthropic | 8,000 | $0.2600 | $0.2600 | $0.2600 | 6,760 | 6,760 |
| `minimax-h3-1080p` | chat | Anthropic | 8,000 | $204.2553 | $204.2553 | $204.2553 | 5,310,638 | 5,310,638 |
| `minimax-h3-2k` | chat | Anthropic | 8,000 | $204.2553 | $204.2553 | $204.2553 | 5,310,638 | 5,310,638 |
| `minimax-h3-768p` | chat | Anthropic | 8,000 | $204.2553 | $204.2553 | $204.2553 | 5,310,638 | 5,310,638 |
| `minimax-m3.1-flash` | chat | MiniMax | 1,048,576 | $0.0450 | $0.1800 | $0.0045 | 1,170 | 4,680 |
| `minimax-m4` | chat | MiniMax | 1,048,576 | $0.3200 | $1.2400 | $0.0200 | 8,320 | 32,240 |
| `pixverse-v6-1080p` | chat | Anthropic | 8,000 | $0.1000 | $0.1000 | $0.1000 | 2,600 | 2,600 |
| `pixverse-v6-720p` | chat | Anthropic | 8,000 | $0.1000 | $0.1000 | $0.1000 | 2,600 | 2,600 |
| `qwen3.8-flash` | chat | Alibaba | 1,048,576 | $0.0960 | $0.2820 | $0.0096 | 2,496 | 7,332 |
| `qwen4-max` | chat | Alibaba | 1,048,576 | $0.4500 | $1.3500 | $0.0225 | 11,700 | 35,100 |
| `seedance-2.0-fast-1080p` | chat | Anthropic | 8,000 | $0.1200 | $0.1200 | $0.1200 | 3,120 | 3,120 |
| `seedance-2.0-fast-480p` | chat | Anthropic | 8,000 | $0.1200 | $0.1200 | $0.1200 | 3,120 | 3,120 |
| `seedance-2.0-fast-720p` | chat | Anthropic | 8,000 | $0.1200 | $0.1200 | $0.1200 | 3,120 | 3,120 |
| `text-embedding-3-large` | embedding | OpenAI | 8,192 | $0.1300 | $0.0000 | $0.0000 | 3,380 | 0 |
| `text-embedding-3-small` | embedding | OpenAI | 8,192 | $0.0200 | $0.0000 | $0.0000 | 520 | 0 |
| `video-magi-2-1080p` | chat | Anthropic | 8,000 | $0.1846 | $0.1846 | $0.1846 | 4,800 | 4,800 |
| `video-magi-2-ultra-i2v-1080p` | chat | Anthropic | 8,000 | $0.2308 | $0.2308 | $0.2308 | 6,000 | 6,000 |
| `wan-2.2-1080p` | chat | Anthropic | 8,000 | $0.1800 | $0.1800 | $0.1800 | 4,680 | 4,680 |
| `xmusic-plus` | chat | Anthropic | 8,000 | $0.0013 | $0.0013 | $0.0013 | 33 | 33 |
| `xmusic-pro` | chat | Anthropic | 8,000 | $0.0051 | $0.0051 | $0.0051 | 133 | 133 |
| `xvoice-plus` | chat | Anthropic | 8,000 | $0.0600 | $0.0600 | $0.0600 | 1,560 | 1,560 |
| `xvoice-pro` | chat | Anthropic | 8,000 | $0.1600 | $0.1600 | $0.1600 | 4,160 | 4,160 |
| `xvoice-pro-flash` | chat | Anthropic | 8,000 | $0.0800 | $0.0800 | $0.0800 | 2,080 | 2,080 |
| `xvoice-standard` | chat | Anthropic | 8,000 | $0.0300 | $0.0300 | $0.0300 | 780 | 780 |

### Active Per-Request Image Models

| Model ID | Vendor | 4K | Price ($/req) | Price (VND/req) |
| :--- | :--- | :---: | ---: | ---: |
| `f-2-dev-1080p` | Anthropic | Standard | $0.0400 | 1,040 |
| `flux.1-kontext-1080p` | Anthropic | Standard | $0.0400 | 1,040 |
| `gpt-2.6-flare` | OpenAI | Standard | $0.0038 | 99 |
| `gpt-2.6-flare-4k` | OpenAI | Yes | $0.0112 | 290 |
| `gpt-2.6-sunburst` | OpenAI | Standard | $0.0048 | 125 |
| `gpt-2.6-sunburst-4k` | OpenAI | Yes | $0.0123 | 320 |
| `jimeng-4.6-4k` | Anthropic | Yes | $0.0500 | 1,300 |
| `qwen-image-3.0-pro-2k` | Anthropic | Standard | $0.0300 | 780 |
| `rh-image-g2-4k` | Anthropic | Yes | $0.0400 | 1,040 |
| `seedream-v5-pro-2k` | Anthropic | Standard | $0.0400 | 1,040 |
| `z-image-turbo-1080p` | Anthropic | Standard | $0.0200 | 520 |

### Unified Multimodal Capabilities

- **Total Active Models:** `67` (Recommended low-cost chat: `xmusic-plus`, 4K image: `gpt-2.6-flare-4k`)
- **XVoice Studio (`studio` tier):** `$0.000243/credit (~6.32 VND/credit)` at `https://x-apikey.com/api/xvoice/tts` — enabled: `dialogue`, `dubbing`, `history`, `isolator`, `ivc`, `music`, `pronunciation_dictionaries`, `sfx`, `sts`, `stt`, `stt_realtime`, `tts`, `voice_changer`, `voice_design`, `voices`
- **ComfyUI Cloud Proxy:** `https://api.x-apikey.com/v1/xcomfy` (`6` workflow bundles)
- **Digital Storefront:** `932` active SKUs across `37` categories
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
