# Cinematic morning provider and local Mac investigation

**Date:** December 26, 2026  
**Spend this pass:** $0  
**Live catalog:** `GET https://openrouter.ai/api/v1/videos/models`  
**Result:** 37 video models. **Kling count: 0.** PixVerse: not listed. Luma: not listed. Sora: not listed.

Availability is not quality. No paid test generation was submitted.

Google’s Gemini API page on this date says Veo 3.1 Preview was shut down there on October 22, 2026. That does **not** match OpenRouter. On OpenRouter, `google/veo-3.1`, `google/veo-3.1-fast`, and `google/veo-3.1-lite` are live today. Sacred Ground’s current path remains OpenRouter, not the Gemini API Veo preview.

## How to read the prices

- Per-second SKUs are taken from the live OpenRouter video catalog.
- Seedance is token-priced. OpenRouter’s published formula is `tokens = width × height × duration × 24 / 1024`. The 5-second and 10-second figures below use native 9:16 sizes where the catalog lists them.
- A listed price is not a usable-shot cost. January 6 needed five Veo jobs to get three usable shots, because two C takes were rejected and still billed.
- Failed-generation billing is not fully published as a single OpenRouter rule. Treat a submitted job as reserved spend until the ledger records the actual result. Do not auto-retry.
- OpenRouter holds estimated cost against an in-flight budget from submit until the job finishes.
- Commercial rights must be confirmed against the provider terms before reuse. This investigation does not treat reuse as cleared.
- An uncapped API key is not free. An existing subscription is not zero incremental cost without a verified usage limit.

## Viable OpenRouter options checked today

| Model | Silent / listed rate | Min duration | 5s | 10s | Native 9:16 | 1080-class | First + last frame | Notes |
|---|---|---|---|---|---|---|---|---|
| `google/veo-3.1` | $0.20/s silent 1080p; $0.40/s with audio | 4s (4/6/8 only) | 6s = $1.20 silent | 8s = $1.60 silent | Yes, 1080×1920 | Yes | Yes | Used for January 6. Not the automatic daily default. |
| `google/veo-3.1-fast` | $0.10/s silent 1080p | 4s | 6s = $0.60 | 8s = $0.80 | Yes | Yes | Yes | Half the January 6 Veo rate. Quality untested. |
| `google/veo-3.1-lite` | $0.05/s silent 1080p; $0.03/s silent 720p | 4s | 6s = $0.30 | 8s = $0.40 | Yes | Yes | Yes | Strongest cheaper native-vertical candidate. Quality untested. |
| `google/gemini-omni-1.2-flash` | catalog lists with-audio SKUs only: $0.104256/s at 1080p | 3s | ~$0.52 | ~$1.04 | Yes | Yes | Yes | Silent SKU not listed. Do not assume silent pricing. |
| `minimax/hailuo-3-max` | $0.08/s at 768p; $0.05/s at 480p; no audio | 5s | $0.40 at 768p | $0.80 at 768p | Yes | 768×1366, not 1080×1920 | Yes | Cheaper, lower resolution. |
| `minimax/hailuo-3` | $0.13/s at 2K | 5s | $0.65 | $1.30 | Yes | 2K | Yes | More expensive than Veo Lite. |
| `minimax/hailuo-2.3` | $0.0817/s | 6s | n/a, min 6s = $0.49 | $0.82 | **No, 16:9 only** | 1920×1080 | First frame only | Not a vertical morning default. |
| `alibaba/wan-3.0` | $0.20/s at 1080p | 2s | $1.00 | $2.00 | Yes | Yes | Yes | Same 1080p rate as Veo 3.1 silent. Not cheaper. |
| `alibaba/wan-3.0-prime` | $0.28/s at 1080p | 2s | $1.40 | $2.80 | Yes | Yes | Yes | More expensive. |
| `alibaba/happywan` | $0.20/s at 1080p | 2s | $1.00 | $2.00 | Yes | Yes | Yes | Same 1080p rate as Wan 3.0. |
| `heygen/heygen-video-1` | $0.075/s at 1080p | 5s | $0.375 | $0.75 | Yes | Yes | First frame only | Untested for cinematic character work. |
| `runway/gen-4.5` | $0.12/s at 720p | 2s | $0.60 | $1.20 | Yes, 720×1280 | 720p only | First frame only | Not native 1080. |
| `runway/aleph-2` | $0.28/s, $0.56 minimum | edit model | n/a | n/a | Yes | edit | Yes | Edit tool, not a cheap generator. |
| `x-ai/grok-imagine-video-1.5` | $0.25/s at 1080p | 1s | $1.25 | $2.50 | Yes | Yes | Yes | More expensive than Veo 3.1 silent. Not the exclusive morning model. |
| `x-ai/grok-imagine-video-1.5-lite` | $0.14/s at listed 1080p + $0.01 image | 1s | $0.71 | $1.41 | Yes | Catalog says 720p upscaled | First frame only | Untested. Do not adopt from price alone. |
| `bytedance/seedance-2.6-flash` | $4.20 / M 1080p tokens | 4s | ~$1.02 at 1080×1920 | ~$2.04 | Yes | Yes | Yes | Token math, not cheaper than Veo Lite. |
| `bytedance/seedance-2.5` | $11.70 / M 1080p tokens | 4s | ~$2.84 | ~$5.69 | Yes | Yes | Yes | Too expensive for a $10 month. |
| `tbc/mischief-2` | $0.02/s at 768p | 5s | $0.10 | $0.20 | Yes | 768p | Yes | Listed cheap. Quality unknown. Do not adopt from price alone. |

Kling remains unavailable on this live OpenRouter catalog. Do not route January work to a Kling ID that is not listed.

No new subscription was purchased. No model was installed.

## Expected cost per usable shot

January 6 usable-shot reality:

- 5 Veo jobs × $0.80 = $4.00
- 3 usable shots
- 2 rejected billed shots
- about **$1.33 per usable Veo 3.1 shot**, not $0.80

If a cheaper model also rejects half its takes, the cheap list price is not the production price.

Planning figure until a cheaper model is proven: keep revision allowance inside the $10 month. Do not spend remaining December funds just because $5.04 is left.

## This Mac

Inspected December 26, 2026. No large model was installed.

| Item | Actual |
|---|---|
| Machine | MacBook Pro, Mac17,8 |
| Processor | Apple M5 Pro, 18 cores (6 Super + 12 Performance), arm64 |
| GPU | Apple M5 Pro, 20 cores, Metal supported |
| Memory | 48 GB unified |
| Disk free | about 521 GiB |
| OS | macOS 26.7.3 |
| PyTorch | 2.8.0, MPS available |
| MLX | present |
| Neural Engine | present on Apple Silicon; no local video model is installed to measure utilization |

Local compositing is practical now: Python, Pillow, OpenCV, bundled FFmpeg, MPS.

Local cinematic image-to-video at January 6 quality is **not proven practical** on this machine. A 1080×1920 commercial shot model is typically a large download, long runtime, high memory pressure, and unmeasured quality. Installing one needs Founder approval. Until a named model is installed and timed, local generation is theoretically possible and operationally unproven.

Practical recommendation: use this Mac as the edit, type, VFX, and library machine. Do not treat it as a replacement Veo today.

## Integration

OpenRouter video jobs already have a local scaffold: data-URI stills, no shop URLs, spend preview, no key printing, no TopView. A cheaper model still needs a bounded Founder spend approval, a dry catalog check, and a usable-shot test. Catalog presence is not authorization.
