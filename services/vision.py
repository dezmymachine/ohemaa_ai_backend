import os
import httpx
from huggingface_hub import InferenceClient

SIGNAL_KEYWORDS = {
    "acne": ["acne", "pimple", "rash", "skin condition", "blemish"],
    "hirsutism": ["facial hair", "hair growth", "beard", "mustache"],
    "hyperpigmentation": [
        "dark skin",
        "hyperpigmentation",
        "melanin",
        "dark spot",
        "patch",
    ],
    "neck_darkening": ["neck", "dark neck"],
    "skin_change": ["skin", "texture", "redness"],
    "hair_change": ["hair", "thinning", "bald"],
}


def analyze_image(image_data: bytes) -> dict:
    hf_token = os.environ.get("HF_TOKEN", "")
    client = InferenceClient("Salesforce/blip-image-captioning-large", token=hf_token)

    caption = client.image_classification(image_data)

    caption_text = ""
    if isinstance(caption, list) and len(caption) > 0:
        caption_text = " ".join([c.label.lower() for c in caption[:5]])
    else:
        caption_text = str(caption).lower()

    detected_signals = set()
    for signal, keywords in SIGNAL_KEYWORDS.items():
        for keyword in keywords:
            if keyword in caption_text:
                detected_signals.add(signal)
                break

    signals = list(detected_signals)
    count = len(signals)

    if count == 0:
        risk_contribution = "low"
    elif count == 1:
        risk_contribution = "moderate"
    else:
        risk_contribution = "high"

    return {
        "vision_labels": [caption_text],
        "detected_signals": signals,
        "risk_contribution": risk_contribution,
    }
