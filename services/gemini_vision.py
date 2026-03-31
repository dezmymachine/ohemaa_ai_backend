from google import genai
import os
import base64
import json

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
client = genai.Client(api_key=GEMINI_API_KEY)

SCAN_AREA_PROMPTS = {
    "face": """Analyze this facial image for clinical signs of hyperandrogenism associated with PCOS. Score each condition from 0.0 to 1.0:
    1. Hirsutism: Excess dark/thick hair on upper lip, chin, jawline, sideburns area
    2. Acne: Persistent/cystic acne around jawline, chin, cheeks
    3. Androgenetic Alopecia: Thinning hair, receding hairline, widened part
    4. Oily Skin/Seborrhea: Visible shine, enlarged pores, greasy appearance
    5. Acanthosis Nigricans: Dark velvety patches on neck/jawline
    
    Return ONLY a JSON object with keys: hirsutism_score, acne_score, alopecia_score, acanthosis_nigricans_score, oily_skin_score, hyperandrogenism_confidence, detected_signs (array of condition names with score > 0.3)""",
    "neck": """Analyze this neck image for acanthosis nigricans - dark, thickened, velvety skin patches in body folds associated with insulin resistance and PCOS.
    Return ONLY a JSON object with keys: acanthosis_nigricans_score (0.0-1.0), hyperandrogenism_confidence (0.0-1.0), detected_signs (array)""",
    "scalp": """Analyze this scalp/hair image for androgenetic alopecia (female pattern hair loss) associated with PCOS. Look for: thinning at crown/vertex, widened part, receding hairline, overall reduced hair density.
    Return ONLY a JSON object with keys: alopecia_score (0.0-1.0), hyperandrogenism_confidence (0.0-1.0), detected_signs (array)""",
    "abdomen": """Analyze this abdominal image for signs of hyperandrogenism: excess hair growth (hirsutism) in male-pattern distribution, dark skin patches (acanthosis nigricans), central weight gain.
    Return ONLY a JSON object with keys: hirsutism_score, acanthosis_nigricans_score, hyperandrogenism_confidence, detected_signs""",
    "back": """Analyze this back image for signs of hyperandrogenism: excess hair growth (hirsutism) in male-pattern distribution, acne, dark skin patches (acanthosis nigricans).
    Return ONLY a JSON object with keys: hirsutism_score, acne_score, acanthosis_nigricans_score, hyperandrogenism_confidence, detected_signs""",
}


def analyze_hyperandrogenism(image_bytes: bytes, scan_area: str = "face") -> dict:
    if not GEMINI_API_KEY:
        # Fallback for development
        return {
            "hirsutism_score": 0.1,
            "acne_score": 0.2,
            "alopecia_score": 0.0,
            "acanthosis_nigricans_score": 0.0,
            "oily_skin_score": 0.1,
            "hyperandrogenism_confidence": 0.3,
            "detected_signs": [],
        }

    image_part = {
        "inline_data": {
            "mime_type": "image/jpeg",
            "data": base64.b64encode(image_bytes).decode(),
        }
    }
    prompt = SCAN_AREA_PROMPTS.get(scan_area, SCAN_AREA_PROMPTS["face"])

    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=[prompt, image_part],
        )

        result_text = response.text.strip()
        # Clean up potential markdown formatting
        if result_text.startswith("```json"):
            result_text = result_text[7:]
        if result_text.endswith("```"):
            result_text = result_text[:-3]
        result_text = result_text.strip()

        result = json.loads(result_text)

        # Ensure all scores exist with defaults
        defaults = {
            "hirsutism_score": 0.0,
            "acne_score": 0.0,
            "alopecia_score": 0.0,
            "acanthosis_nigricans_score": 0.0,
            "oily_skin_score": 0.0,
            "hyperandrogenism_confidence": 0.0,
            "detected_signs": [],
        }

        # Update with result values, ensuring they are floats
        for key in defaults:
            if key in result:
                if key != "detected_signs":
                    defaults[key] = float(result[key])
                else:
                    defaults[key] = result[key]
            # else keep default

        return defaults
    except Exception as e:
        print(f"Gemini API error: {e}")
        # Return default low scores on error
        return {
            "hirsutism_score": 0.0,
            "acne_score": 0.0,
            "alopecia_score": 0.0,
            "acanthosis_nigricans_score": 0.0,
            "oily_skin_score": 0.0,
            "hyperandrogenism_confidence": 0.0,
            "detected_signs": [],
        }
