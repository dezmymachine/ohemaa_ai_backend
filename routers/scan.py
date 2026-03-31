import uuid
import os
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from db.client import supabase
from services.gemini_vision import analyze_hyperandrogenism

router = APIRouter()

BUCKET = "scan-temp"


@router.post("/analyze")
async def analyze_scan(
    session_id: str = Form(...),
    scan_type: str = Form(...),
    image: UploadFile = File(...),
):
    # Accept expanded scan types for hyperandrogenism assessment
    valid_scan_types = ("face", "neck", "scalp", "abdomen", "back")
    if scan_type not in valid_scan_types:
        raise HTTPException(
            status_code=400, detail=f"scan_type must be one of {valid_scan_types}"
        )

    try:
        file_bytes = await image.read()
        file_name = f"{uuid.uuid4()}.jpg"

        upload_response = supabase.storage.from_(BUCKET).upload(
            path=file_name,
            file=file_bytes,
            file_options={"content-type": image.content_type or "image/jpeg"},
        )

        public_url = supabase.storage.from_(BUCKET).get_public_url(file_name)

        try:
            # Use new Gemini vision service
            gemini_result = analyze_hyperandrogenism(file_bytes, scan_type)
        except Exception as e:
            supabase.storage.from_(BUCKET).remove([file_name])
            raise HTTPException(status_code=502, detail=f"Vision API error: {str(e)}")

        supabase.storage.from_(BUCKET).remove([file_name])

        payload = {
            "session_id": session_id,
            "scan_type": scan_type,
            "gemini_labels": gemini_result["detected_signs"],
            "hirsutism_score": gemini_result["hirsutism_score"],
            "acne_score": gemini_result["acne_score"],
            "alopecia_score": gemini_result["alopecia_score"],
            "acanthosis_nigricans_score": gemini_result["acanthosis_nigricans_score"],
            "oily_skin_score": gemini_result["oily_skin_score"],
            "hyperandrogenism_confidence": gemini_result["hyperandrogenism_confidence"],
        }

        result = supabase.table("scan_results").insert(payload).execute()

        if not result.data:
            raise HTTPException(status_code=500, detail="Failed to store scan result")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {
        "scan_id": result.data[0]["id"],
        "scan_type": scan_type,
        "hirsutism_score": gemini_result["hirsutism_score"],
        "acne_score": gemini_result["acne_score"],
        "alopecia_score": gemini_result["alopecia_score"],
        "acanthosis_nigricans_score": gemini_result["acanthosis_nigricans_score"],
        "oily_skin_score": gemini_result["oily_skin_score"],
        "hyperandrogenism_confidence": gemini_result["hyperandrogenism_confidence"],
        "detected_signs": gemini_result["detected_signs"],
    }
