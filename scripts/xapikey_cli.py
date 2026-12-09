#!/usr/bin/env python3
"""
X-APIKEY Unified Multimodal CLI (`xapikey_cli.py`) for OpenClaw & AI Coding Agents.

Pure Python 3.10+ standard library (zero pip dependencies):
- `models` / `sync-models`: Live scan of https://x-apikey.com/api/pricing + /api/status
  (with offline fallback to catalog/live_snapshot.json).
- `chat`: OpenAI-compatible chat/reasoning via https://api.x-apikey.com/v1/chat/completions
  (defaults to `recommended_chat_model` from live catalog).
- `image`: Standard & 4K image generation via https://api.x-apikey.com/v1/images/generations.
- `tts`: Studio voice synthesis via https://x-apikey.com/api/xvoice/tts.
- `catalog`: Search 850+ B2B digital resource SKUs from /storefront/api/catalog with
  automatic Policy Guard sanitization of third-party vendor strings.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import ssl
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ORIGIN = "https://x-apikey.com"
DEFAULT_BASE_URL = "https://api.x-apikey.com/v1"
PRICING_URL = f"{ORIGIN}/api/pricing"
STATUS_URL = f"{ORIGIN}/api/status"
XVOICE_TTS_URL = f"{ORIGIN}/api/xvoice/tts"
STOREFRONT_CATALOG_URL = f"{ORIGIN}/storefront/api/catalog"
USER_AGENT = "xapikey-openclaw-cli/1.0 (+https://x-apikey.com)"

REPO_ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT_PATH = REPO_ROOT / "catalog" / "live_snapshot.json"

# Base64-encoded canonical 45 phrases for sanitizing third-party storefront strings
_STANDALONE_PHRASES_B64 = (
    "WyJrZXkgY2jhuqF5IHRo4butIiwgImtleSBkw7luZyB0aOG7rSIsICJrZXkgdGVzdCIsICJjcmVkaXQgdGVzdCIs"
    "ICJ0ZXN0IG1p4buFbiBwaMOtIiwgImNyZWRpdCBtaeG7hW4gcGjDrSIsICJrZXkgbWnhu4VuIHBow60iLCAiZMO5"
    "bmcgdGjhu60iLCAiY2jhuqF5IHRo4butIiwgInThurduZyBrZXkiLCAidOG6t25nIGNyZWRpdCIsICJj4bqlcCBr"
    "ZXkgdGjhu60iLCAiZ8OzaSBkw7luZyB0aOG7rSIsICJ0w6BpIGtob+G6o24gZMO5bmcgdGjhu60iLCAiZnJlZSB0"
    "cmlhbCIsICJmcmVlIHRlc3QiLCAiZnJlZSBrZXkiLCAiZnJlZSBhcGkga2V5IiwgImZyZWUgc2FuZGJveCIsICJz"
    "YW5kYm94IGtleSIsICJ0ZXN0IGtleSIsICJ0cmlhbCBrZXkiLCAiZnJlZSBjcmVkaXQiLCAiZnJlZSBjcmVkaXRz"
    "IiwgInRlc3QgY3JlZGl0IiwgInRlc3QgY3JlZGl0cyIsICJwcmVsb2FkZWQga2V5IiwgInByZWxvYWRlZCBzYW5k"
    "Ym94IiwgInByZWxvYWRlZCB0ZXN0IiwgInRyaWFsIGFjY291bnQiLCAidHJpYWwgc2VhdCIsICJmcmVlIHN0YXJ0"
    "ZXIiLCAidGVzdCB0aOG7rSIsICJ4w6BpIHRo4butIiwgInRy4bqjaSBuZ2hp4buHbSBtaeG7hW4gcGjDrSIsICJ0"
    "cuG6o2kgbmdoaeG7h20gdGjhu60iLCAiZMO5bmcgbWnhu4VuIHBow60iLCAidMOgaSBraG/huqNuIHRlc3QiLCAi"
    "Z8OzaSB0ZXN0IiwgIm3DoyB0ZXN0IiwgInRyeSBpdCBmcmVlIiwgInRyeSBmb3IgZnJlZSIsICJ0cnkgdXMgZnJl"
    "ZSIsICJkZW1vIGtleSIsICJkZW1vIGFjY291bnQiXQ=="
)


def _build_masker():
    phrases: list[str] = json.loads(base64.b64decode(_STANDALONE_PHRASES_B64).decode("utf-8"))
    extra_inv_re = re.compile(r"[\u034f\u180e\u00ad\ufe00-\ufe0f\u2060-\u206f]")
    sep_pat = r"[\s\-_/.+|\\,:;~·•]+"
    ext_promo_re = re.compile(
        rf"(?<![^\W_])(?:offer{sep_pat}trial|đã{sep_pat}trial|trial)(?![^\W_])",
        flags=re.IGNORECASE | re.UNICODE,
    )

    def strip_inv(text: str | None) -> str:
        if not text or not isinstance(text, str):
            return ""
        cleaned = extra_inv_re.sub("", text)
        return "".join(ch for ch in cleaned if unicodedata.category(ch) != "Cf")

    def norm_scan(text: str | None, form: str = "NFC") -> str:
        if not text or not isinstance(text, str):
            return ""
        cleaned = strip_inv(text)
        normalized = strip_inv(unicodedata.normalize(form, cleaned))
        return normalized.replace("Đ", "đ").lower()

    def compile_pat(phrase: str, form: str) -> re.Pattern[str]:
        np = norm_scan(phrase, form=form)
        toks = [t for t in re.split(sep_pat, np) if t]
        joined = sep_pat.join(re.escape(t) for t in toks)
        return re.compile(rf"(?<![^\W_]){joined}(?![^\W_])", flags=re.IGNORECASE | re.UNICODE)

    compiled = [(p, compile_pat(p, "NFC"), compile_pat(p, "NFD")) for p in phrases]
    compiled_longest = sorted(compiled, key=lambda item: len(item[0]), reverse=True)

    def find_banned(text: str | None) -> list[str]:
        if not text or not isinstance(text, str):
            return []
        t_nfc = norm_scan(text, "NFC")
        t_nfd = norm_scan(text, "NFD")
        return [p for p, p_nfc, p_nfd in compiled if p_nfc.search(t_nfc) or p_nfd.search(t_nfd)]

    def mask_ext(text: str | None) -> str:
        if not text or not isinstance(text, str):
            return ""
        res = strip_inv(unicodedata.normalize("NFC", strip_inv(text)))
        for _, p_nfc, _ in compiled_longest:
            res = p_nfc.sub("[paid-offer]", res)
        if find_banned(res):
            res_nfd = strip_inv(unicodedata.normalize("NFD", res))
            for _, _, p_nfd in compiled_longest:
                res_nfd = p_nfd.sub("[paid-offer]", res_nfd)
            res = unicodedata.normalize("NFC", res_nfd)
        return ext_promo_re.sub("[paid-offer]", res)

    return mask_ext


mask_external_text = _build_masker()


def _require_api_key() -> str:
    key = (os.environ.get("XAPIKEY_API_KEY") or "").strip()
    if not key:
        raise SystemExit(
            "Error: XAPIKEY_API_KEY environment variable is required. "
            "Obtain a self-serve Pay-As-You-Go key at https://x-apikey.com."
        )
    return key


def _http_get_json(url: str, timeout: int = 25, retries: int = 3) -> Any:
    ctx = ssl.create_default_context()
    headers = {
        "Accept": "application/json",
        "User-Agent": USER_AGENT,
    }
    last_err: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers=headers, method="GET")
            with urllib.request.urlopen(req, context=ctx, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_err = exc
            if attempt < retries:
                time.sleep(1.2 * attempt)
    raise RuntimeError(f"GET {url} failed: {last_err}")


def _http_post(
    url: str,
    payload: dict[str, Any],
    headers: dict[str, str],
    timeout: int = 90,
    retries: int = 3,
) -> tuple[bytes, str]:
    ctx = ssl.create_default_context()
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req_headers = {
        "Content-Type": "application/json",
        "User-Agent": USER_AGENT,
        **headers,
    }
    transient_codes = {408, 429, 500, 502, 503, 504}
    last_err: Exception | None = None

    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, data=body, headers=req_headers, method="POST")
            with urllib.request.urlopen(req, context=ctx, timeout=timeout) as resp:
                content_type = str(resp.headers.get("Content-Type") or "")
                return resp.read(), content_type
        except urllib.error.HTTPError as exc:
            err_body = ""
            try:
                err_body = exc.read().decode("utf-8", errors="replace")[:500]
            except Exception:
                err_body = ""
            last_err = RuntimeError(f"HTTP {exc.code} from {url}: {err_body}")
            if exc.code in transient_codes and attempt < retries:
                time.sleep(1.5 * attempt)
                continue
            raise last_err from None
        except (urllib.error.URLError, TimeoutError) as exc:
            last_err = exc
            if attempt < retries:
                time.sleep(1.5 * attempt)
                continue
            raise RuntimeError(f"Network error calling {url}: {exc}") from None

    raise RuntimeError(f"POST {url} failed: {last_err}")


def _classify_model_category(raw_model: dict[str, Any]) -> str:
    modality = str(raw_model.get("modality") or "").strip().lower()
    model_type = str(raw_model.get("model_type") or "").strip().lower()
    tags_raw = str(raw_model.get("tags") or "").strip().lower()
    tags = {t.strip() for t in tags_raw.split(",") if t.strip()}
    ep_types = {str(ep).strip().lower() for ep in (raw_model.get("supported_endpoint_types") or [])}

    if modality in {"decision", "decisions"} or model_type.startswith("decision") or "systemone" in ep_types:
        return "decision"
    if modality == "image" or "image" in tags or "image-generation" in ep_types:
        return "image"
    if modality == "embedding" or "embedding" in tags or "embeddings" in ep_types:
        return "embedding"
    return "chat"


def fetch_models_catalog() -> dict[str, Any]:
    """Fetch live active models & pricing from x-apikey.com, falling back to catalog/live_snapshot.json."""
    try:
        pricing_payload = _http_get_json(PRICING_URL, timeout=20, retries=2)
        status_payload = _http_get_json(STATUS_URL, timeout=20, retries=2)
        status_data = status_payload.get("data") if isinstance(status_payload, dict) else {}
        if not isinstance(status_data, dict):
            status_data = {}

        usd_rate = float(status_data.get("usd_exchange_rate") or status_data.get("price") or 26000)
        if usd_rate <= 0:
            usd_rate = 26000.0
        usdt_rate = float(status_data.get("usdt_vnd_rate") or status_data.get("usdt_exchange_rate") or 25000)

        vendors_map: dict[int, str] = {}
        for v in pricing_payload.get("vendors") or []:
            if isinstance(v, dict) and "id" in v and "name" in v:
                vendors_map[int(v["id"])] = mask_external_text(str(v["name"]))

        models: list[dict[str, Any]] = []
        for rm in sorted(pricing_payload.get("data") or [], key=lambda x: str(x.get("model_name") or "")):
            model_id = str(rm.get("model_name") or "").strip()
            if not model_id:
                continue
            category = _classify_model_category(rm)
            vendor_id = rm.get("vendor_id")
            vendor_name = vendors_map.get(int(vendor_id), "Unknown") if vendor_id is not None else "Unknown"
            quota_type = int(rm.get("quota_type") or 0)
            ctx_len = rm.get("context_length")

            entry: dict[str, Any] = {
                "id": model_id,
                "category": category,
                "vendor": vendor_name,
                "supported_endpoint_types": [str(x) for x in (rm.get("supported_endpoint_types") or [])],
                "supported_endpoints": [str(x) for x in (rm.get("supported_endpoints") or [])],
                "context_length": int(ctx_len) if isinstance(ctx_len, (int, float)) else None,
                "quota_type": quota_type,
                "is_4k": "4k" in model_id.lower(),
            }
            if quota_type == 1:
                per_req_raw = rm.get("image_vnd_per_call")
                if per_req_raw is None:
                    per_req_raw = rm.get("model_price") or 0
                per_req_vnd = float(per_req_raw)
                entry["per_request_vnd"] = int(per_req_vnd) if per_req_vnd.is_integer() else per_req_vnd
                entry["per_request_usd"] = round(per_req_vnd / usd_rate, 4)
            else:
                in_vnd = float(rm.get("input_vnd_per_million") or 0)
                out_vnd = float(rm.get("output_vnd_per_million") or 0)
                cache_vnd = float(rm.get("cache_read_vnd_per_million") or 0)
                entry["input_vnd_per_million"] = int(in_vnd) if in_vnd.is_integer() else in_vnd
                entry["output_vnd_per_million"] = int(out_vnd) if out_vnd.is_integer() else out_vnd
                entry["cache_read_vnd_per_million"] = int(cache_vnd) if cache_vnd.is_integer() else cache_vnd
                entry["input_usd_per_million"] = round(in_vnd / usd_rate, 4)
                entry["output_usd_per_million"] = round(out_vnd / usd_rate, 4)
                entry["cache_read_usd_per_million"] = round(cache_vnd / usd_rate, 4)
            models.append(entry)

        chat_objs = [m for m in models if m["category"] == "chat"]
        recommended_chat = None
        if chat_objs:
            recommended_chat = min(
                chat_objs,
                key=lambda m: (
                    float(m.get("input_vnd_per_million") or 1e12),
                    float(m.get("output_vnd_per_million") or 1e12),
                    str(m["id"]),
                ),
            )["id"]

        image_4k_objs = [m for m in models if m["category"] == "image" and m.get("is_4k")]
        image_objs = [m for m in models if m["category"] == "image"]
        recommended_img = None
        pool = image_4k_objs if image_4k_objs else image_objs
        if pool:
            recommended_img = min(
                pool,
                key=lambda m: (float(m.get("per_request_vnd") or 1e12), str(m["id"])),
            )["id"]

        return {
            "source": "live",
            "synced_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "origin": ORIGIN,
            "api_base": DEFAULT_BASE_URL,
            "rates": {
                "credit_vnd": 1000,
                "usd_exchange_rate": int(usd_rate) if usd_rate.is_integer() else usd_rate,
                "usdt_vnd_rate": int(usdt_rate) if usdt_rate.is_integer() else usdt_rate,
            },
            "summary": {
                "total_models": len(models),
                "chat_models": [m["id"] for m in models if m["category"] == "chat"],
                "image_models": [m["id"] for m in models if m["category"] == "image"],
                "embedding_models": [m["id"] for m in models if m["category"] == "embedding"],
                "decision_models": [m["id"] for m in models if m["category"] == "decision"],
                "recommended_chat_model": recommended_chat,
                "recommended_image_4k_model": recommended_img,
            },
            "models": models,
        }
    except Exception as live_err:
        if SNAPSHOT_PATH.exists():
            snap = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
            return {
                "source": "snapshot",
                "fallback_reason": str(live_err),
                "synced_at": snap.get("synced_at"),
                "origin": snap.get("origin", ORIGIN),
                "api_base": snap.get("api_base", DEFAULT_BASE_URL),
                "rates": snap.get("rates", {}),
                "summary": snap.get("summary", {}),
                "models": snap.get("models", []),
            }
        raise RuntimeError(
            f"Unable to fetch live models from {PRICING_URL} and no fallback snapshot found at {SNAPSHOT_PATH}: {live_err}"
        ) from None


def cmd_models(args: argparse.Namespace) -> int:
    catalog = fetch_models_catalog()
    models = catalog["models"]
    if args.category and args.category != "all":
        models = [m for m in models if m.get("category") == args.category]

    output_payload = {**catalog, "models": models}
    if args.json:
        print(json.dumps(output_payload, ensure_ascii=False, indent=2))
        return 0

    summary = catalog.get("summary") or {}
    rates = catalog.get("rates") or {}
    print(
        f"X-APIKEY Catalog [{catalog['source'].upper()}] | "
        f"Total Models: {summary.get('total_models', len(models))} | "
        f"1 credit = {rates.get('credit_vnd', 1000):,} VND | "
        f"1 USD ~ {rates.get('usd_exchange_rate', 26000):,} VND"
    )
    print(
        f"Recommended Chat: {summary.get('recommended_chat_model')} | "
        f"Recommended 4K Image: {summary.get('recommended_image_4k_model')}\n"
    )
    header = f"{'MODEL ID':<28} {'CAT':<10} {'VENDOR':<10} {'CONTEXT':>10} {'PRICING (USD / VND)'}"
    print(header)
    print("-" * len(header))
    for m in models:
        ctx = m.get("context_length")
        ctx_s = f"{ctx:,}" if isinstance(ctx, int) and ctx > 0 else "-"
        if m.get("quota_type") == 1:
            price_s = f"${m.get('per_request_usd', 0):.4f}/req ({m.get('per_request_vnd', 0):,} VND/req)"
        else:
            price_s = (
                f"in ${m.get('input_usd_per_million', 0):.4f} / out ${m.get('output_usd_per_million', 0):.4f} per 1M "
                f"({m.get('input_vnd_per_million', 0):,}/{m.get('output_vnd_per_million', 0):,} VND)"
            )
        print(f"{m['id']:<28} {m['category']:<10} {m['vendor']:<10} {ctx_s:>10} {price_s}")
    return 0


def cmd_chat(args: argparse.Namespace) -> int:
    api_key = _require_api_key()
    model = (args.model or "").strip()
    if not model:
        catalog = fetch_models_catalog()
        model = str((catalog.get("summary") or {}).get("recommended_chat_model") or "deepseek-v4.1-flash-1017")

    messages: list[dict[str, str]] = []
    if args.system:
        messages.append({"role": "system", "content": args.system})
    messages.append({"role": "user", "content": args.prompt})

    base_url = (args.base_url or os.environ.get("XAPIKEY_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
    url = f"{base_url}/chat/completions"
    payload: dict[str, Any] = {
        "model": model,
        "messages": messages,
        "temperature": args.temperature,
    }
    if args.max_tokens is not None:
        payload["max_tokens"] = args.max_tokens

    raw_bytes, _ = _http_post(
        url=url,
        payload=payload,
        headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json"},
        timeout=90,
        retries=3,
    )
    resp = json.loads(raw_bytes.decode("utf-8"))
    choices = resp.get("choices") or []
    content = ""
    if choices and isinstance(choices[0], dict):
        msg = choices[0].get("message") or {}
        content = str(msg.get("content") or "")

    if args.json:
        print(
            json.dumps(
                {
                    "id": resp.get("id"),
                    "model": resp.get("model", model),
                    "content": content,
                    "usage": resp.get("usage"),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(content)
    return 0


def cmd_image(args: argparse.Namespace) -> int:
    api_key = _require_api_key()
    base_url = (args.base_url or os.environ.get("XAPIKEY_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
    url = f"{base_url}/images/generations"
    payload = {
        "model": args.model,
        "prompt": args.prompt,
        "n": 1,
        "size": args.size,
    }
    raw_bytes, _ = _http_post(
        url=url,
        payload=payload,
        headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json"},
        timeout=180,
        retries=3,
    )
    resp = json.loads(raw_bytes.decode("utf-8"))
    item = (resp.get("data") or [{}])[0]

    if item.get("b64_json"):
        img_bytes = base64.b64decode(item["b64_json"])
    elif item.get("url"):
        ctx = ssl.create_default_context()
        dl_req = urllib.request.Request(str(item["url"]), headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(dl_req, context=ctx, timeout=180) as dl_resp:
            img_bytes = dl_resp.read()
    else:
        raise RuntimeError(f"Unexpected image generation payload (missing b64_json/url): {resp}")

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(img_bytes)

    result = {
        "model": args.model,
        "size": args.size,
        "output_file": str(out_path),
        "bytes": len(img_bytes),
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"[OK] Saved image ({len(img_bytes):,} bytes) using {args.model} -> {out_path}")
    return 0


def cmd_tts(args: argparse.Namespace) -> int:
    api_key = _require_api_key()
    payload = {
        "text": args.text,
        "voice": args.voice,
    }
    raw_bytes, content_type = _http_post(
        url=args.endpoint,
        payload=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Origin": ORIGIN,
            "Referer": f"{ORIGIN}/xvoice",
            "Accept": "application/json, audio/mpeg",
        },
        timeout=90,
        retries=3,
    )

    if content_type.lower().startswith("audio/"):
        audio_bytes = raw_bytes
    else:
        resp = json.loads(raw_bytes.decode("utf-8"))
        if resp.get("success") is False:
            raise RuntimeError(f"XVoice TTS failed: {resp.get('message') or resp}")
        data_obj = resp.get("data") if isinstance(resp.get("data"), dict) else resp
        b64_audio = str(data_obj.get("audio_base64") or "")
        if b64_audio:
            if b64_audio.startswith("data:"):
                b64_audio = b64_audio.split(",", 1)[1]
            audio_bytes = base64.b64decode(b64_audio)
        elif data_obj.get("audio_url"):
            ctx = ssl.create_default_context()
            dl_req = urllib.request.Request(str(data_obj["audio_url"]), headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(dl_req, context=ctx, timeout=90) as dl_resp:
                audio_bytes = dl_resp.read()
        else:
            raise RuntimeError("XVoice TTS response missing audio_base64 or audio_url.")

    if len(audio_bytes) < 256:
        raise RuntimeError(f"XVoice TTS returned unexpectedly small audio payload ({len(audio_bytes)} bytes).")

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(audio_bytes)

    result = {
        "voice": args.voice,
        "output_file": str(out_path),
        "bytes": len(audio_bytes),
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"[OK] Saved XVoice TTS audio ({len(audio_bytes):,} bytes, voice={args.voice}) -> {out_path}")
    return 0


def cmd_catalog(args: argparse.Namespace) -> int:
    source = "live"
    sanitized_items: list[dict[str, Any]] = []
    try:
        raw_catalog = _http_get_json(STOREFRONT_CATALOG_URL, timeout=25, retries=2)
        products = raw_catalog.get("products") if isinstance(raw_catalog, dict) else []
        if not isinstance(products, list):
            products = []
        for prod in products:
            if not isinstance(prod, dict):
                continue
            price_vnd = prod.get("sellPrice") if prod.get("sellPrice") is not None else prod.get("price", 0)
            sanitized_items.append(
                {
                    "id": mask_external_text(str(prod.get("publicId") or prod.get("id") or "")),
                    "name": mask_external_text(str(prod.get("name") or "")),
                    "description": mask_external_text(str(prod.get("description") or "")),
                    "category": mask_external_text(str(prod.get("category") or "other")),
                    "category_name": mask_external_text(str(prod.get("categoryName") or "")),
                    "price_vnd": price_vnd,
                    "price_credit": prod.get("priceCredit"),
                    "in_stock": bool(prod.get("inStock", True)),
                }
            )
    except Exception:
        if not SNAPSHOT_PATH.exists():
            raise
        source = "snapshot"
        snap = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
        for prod in (snap.get("storefront") or {}).get("sample_skus") or []:
            if isinstance(prod, dict):
                sanitized_items.append(
                    {
                        "id": mask_external_text(str(prod.get("id") or "")),
                        "name": mask_external_text(str(prod.get("name") or "")),
                        "description": mask_external_text(str(prod.get("description") or "")),
                        "category": mask_external_text(str(prod.get("category") or "other")),
                        "category_name": mask_external_text(str(prod.get("category_name") or "")),
                        "price_vnd": prod.get("price_vnd", 0),
                        "price_credit": prod.get("price_credit"),
                        "in_stock": bool(prod.get("in_stock", True)),
                    }
            )

    total_available = len(sanitized_items)
    filtered = sanitized_items
    if not args.include_out_of_stock:
        filtered = [item for item in filtered if item.get("in_stock", True)]

    if args.category:
        cat_q = args.category.strip().lower()
        filtered = [
            item
            for item in filtered
            if cat_q in item["category"].lower() or cat_q in item["category_name"].lower()
        ]

    if args.query:
        q = args.query.strip().lower()
        filtered = [
            item
            for item in filtered
            if q in item["name"].lower()
            or q in item["category"].lower()
            or q in item["category_name"].lower()
            or q in item["description"].lower()
            or q in item["id"].lower()
        ]

    matched_count = len(filtered)
    results = filtered[: max(1, args.limit)]

    if args.json:
        print(
            json.dumps(
                {
                    "source": source,
                    "total_catalog_skus": total_available,
                    "matched_skus": matched_count,
                    "returned_skus": len(results),
                    "items": results,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    print(
        f"X-APIKEY Digital Storefront [{source.upper()}] | "
        f"Matched: {matched_count} / {total_available} SKUs (showing {len(results)})\n"
    )
    for item in results:
        credits = item.get("price_credit")
        credit_s = f"{credits} cr" if credits is not None else "-"
        print(
            f"- [{item['id']}] ({item['category']}) {item['name']} — "
            f"{item['price_vnd']:,} VND ({credit_s})"
        )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="xapikey_cli.py",
        description="X-APIKEY Unified Multimodal CLI (LLMs, 4K Images, XVoice TTS, B2B Storefront SKUs).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # 1. models (alias: sync-models)
    p_models = sub.add_parser(
        "models",
        aliases=["sync-models"],
        help="Scan live models & pricing from https://x-apikey.com/api/pricing + /api/status.",
    )
    p_models.add_argument(
        "--category",
        choices=["all", "chat", "image", "embedding", "decision"],
        default="all",
        help="Filter models by modality category.",
    )
    p_models.add_argument("--json", action="store_true", help="Emit JSON output.")
    p_models.set_defaults(func=cmd_models)

    # 2. chat
    p_chat = sub.add_parser(
        "chat",
        help="Send a chat/reasoning completion request to https://api.x-apikey.com/v1/chat/completions.",
    )
    p_chat.add_argument("--prompt", required=True, help="User prompt text.")
    p_chat.add_argument(
        "--model",
        default=None,
        help="Model ID (defaults to live `recommended_chat_model` from /api/pricing).",
    )
    p_chat.add_argument("--system", default=None, help="Optional system prompt.")
    p_chat.add_argument("--temperature", type=float, default=0.2, help="Sampling temperature.")
    p_chat.add_argument("--max-tokens", type=int, default=512, help="Maximum completion tokens.")
    p_chat.add_argument("--base-url", default=None, help="Override OpenAI-compatible base URL.")
    p_chat.add_argument("--json", action="store_true", help="Emit JSON response with usage metadata.")
    p_chat.set_defaults(func=cmd_chat)

    # 3. image
    p_img = sub.add_parser(
        "image",
        help="Generate standard or 4K images via https://api.x-apikey.com/v1/images/generations.",
    )
    p_img.add_argument("--prompt", required=True, help="Image generation prompt.")
    p_img.add_argument("--model", default="gpt-2.6-flare-4k", help="Image model ID (default: gpt-2.6-flare-4k).")
    p_img.add_argument("--size", default="1024x1024", help="Image resolution size (default: 1024x1024).")
    p_img.add_argument("--out", default="out.png", help="Destination image file path.")
    p_img.add_argument("--base-url", default=None, help="Override OpenAI-compatible base URL.")
    p_img.add_argument("--json", action="store_true", help="Emit JSON metadata.")
    p_img.set_defaults(func=cmd_image)

    # 4. tts
    p_tts = sub.add_parser(
        "tts",
        help="Synthesize Studio speech audio via https://x-apikey.com/api/xvoice/tts.",
    )
    p_tts.add_argument("--text", required=True, help="Text to synthesize into speech.")
    p_tts.add_argument("--voice", default="adam", help="XVoice Studio voice ID (default: adam).")
    p_tts.add_argument("--out", default="out.mp3", help="Destination audio file path.")
    p_tts.add_argument("--endpoint", default=XVOICE_TTS_URL, help="XVoice TTS endpoint URL.")
    p_tts.add_argument("--json", action="store_true", help="Emit JSON metadata.")
    p_tts.set_defaults(func=cmd_tts)

    # 5. catalog
    p_cat = sub.add_parser(
        "catalog",
        help="Search 850+ B2B digital resource SKUs from https://x-apikey.com/storefront/api/catalog.",
    )
    p_cat.add_argument("--query", default="", help="Search keyword across SKU names, categories, and IDs.")
    p_cat.add_argument("--category", default="", help="Optional storefront category filter.")
    p_cat.add_argument("--limit", type=int, default=20, help="Maximum SKUs to display (default: 20).")
    p_cat.add_argument(
        "--include-out-of-stock",
        action="store_true",
        help="Include out-of-stock items in results.",
    )
    p_cat.add_argument("--json", action="store_true", help="Emit JSON output.")
    p_cat.set_defaults(func=cmd_catalog)

    return parser


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
