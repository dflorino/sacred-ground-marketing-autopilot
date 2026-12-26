"""Local compositing and effect classification. Zoom-only is not a cinematic effect."""

from __future__ import annotations

from typing import Any, Dict

from PIL import Image, ImageEnhance, ImageFilter

EFFECT_CLASS = {
    "ken_burns_zoom": "A",
    "inner_skin_glow_pulse": "A",
    "kinetic_typography": "A",
    "light_wipe_transition": "A",
    "card_perspective_flip": "A",
    "alpha_logo_overlay": "A",
    "runes_moving_under_skin": "B",
    "eye_opens_onto_universe": "B",
    "cards_emerge_from_pupil": "C",
    "living_illustration_raises_hand": "B",
    "perfect_model_generated_headline": "D",
}


def classify_effect(name: str) -> Dict[str, Any]:
    klass = EFFECT_CLASS.get(name, "D")
    labels = {
        "A": "local_compositing",
        "B": "ai_generated_motion",
        "C": "ai_motion_plus_local_compositing",
        "D": "not_currently_available",
    }
    return {
        "effect": name,
        "class": klass,
        "label": labels[klass],
        "zoom_only_insufficient": name == "ken_burns_zoom",
    }


def pulse_inner_glow(src: Image.Image, amount: float) -> Image.Image:
    """Local timing pulse for the animatic. Not a finished cinematic transformation."""
    base = src.convert("RGB")
    glow = ImageEnhance.Brightness(base).enhance(1.0 + 0.08 * amount)
    gold = Image.new("RGB", base.size, (238, 191, 42))
    mixed = Image.blend(glow, gold, 0.06 * amount)
    return mixed.filter(ImageFilter.SMOOTH)


def paste_logo(canvas: Image.Image, logo_path: str, *, opacity: float = 0.85) -> Image.Image:
    out = canvas.convert("RGBA")
    logo = Image.open(logo_path).convert("RGBA")
    target_w = max(72, int(out.width * 0.11))
    ratio = target_w / logo.width
    logo = logo.resize((target_w, int(logo.height * ratio)), Image.Resampling.LANCZOS)
    alpha = logo.split()[-1].point(lambda p: int(p * opacity))
    logo.putalpha(alpha)
    x = int(out.width * 0.05)
    y = out.height - logo.height - int(out.height * 0.05)
    out.alpha_composite(logo, (x, y))
    return out
