from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import date


class SessionResponse(BaseModel):
    session_id: str


class CycleLogRequest(BaseModel):
    session_id: str
    cycle_start: date
    cycle_end: Optional[date] = None
    notes: Optional[str] = None


class SymptomLogRequest(BaseModel):
    session_id: str
    has_acne: bool = False
    has_hair_loss: bool = False
    has_weight_gain: bool = False
    has_fatigue: bool = False
    has_mood_swings: bool = False
    bmi: Optional[float] = None
    notes: Optional[str] = None


class UserProfileRequest(BaseModel):
    session_id: str
    full_name: Optional[str] = None
    age: Optional[int] = None
    year_of_birth: Optional[int] = None
    weight_kg: Optional[float] = None
    height_cm: Optional[float] = None
    is_pregnant: bool = False
    birth_control_method: Optional[str] = None
    health_conditions: Optional[List[str]] = None
    periods_regular: Optional[bool] = None  # True, False, or None for not_sure


class UserProfileResponse(UserProfileRequest):
    bmi: Optional[float] = None


class PeriodLogRequest(BaseModel):
    session_id: str
    period_start_date: date
    period_end_date: Optional[date] = None
    flow_intensity: Optional[str] = None  # light, medium, heavy, none
    notes: Optional[str] = None


class PeriodLogResponse(PeriodLogRequest):
    id: str
    created_at: Optional[str] = None


class SymptomLogRequest(BaseModel):
    session_id: str
    has_acne: bool = False
    has_hair_loss: bool = False
    has_weight_gain: bool = False
    has_fatigue: bool = False
    has_mood_swings: bool = False
    bmi: Optional[float] = None
    cramps: bool = False
    bloating: bool = False
    tender_breasts: bool = False
    backache: bool = False
    sleep_impact: bool = False
    sleep_hours: Optional[int] = None
    sleep_quality: Optional[str] = None  # poor, fair, good, excellent, none
    notes: Optional[str] = None


class SleepLogRequest(BaseModel):
    session_id: str
    sleep_hours: int
    sleep_quality: str  # poor, fair, good, excellent, none
    sleep_impact: bool = False  # whether cycle impacts sleep


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    session_id: str
    message: str
    history: List[ChatMessage] = []


class ChatResponse(BaseModel):
    reply: str


class NutritionRequest(BaseModel):
    food_query: str


class NutritionResponse(BaseModel):
    matched_food: Optional[str]
    pcos_friendly: Optional[bool]
    gi_index: Optional[int]
    recommendation: str
    alternatives: List[str]


class RiskRequest(BaseModel):
    session_id: str


class RiskResponse(BaseModel):
    score_value: int
    risk_level: str
    contributing_factors: Dict[str, Any]


# New models for Rotterdam criteria
class AnovulationResponse(BaseModel):
    session_id: str
    anovulation_likelihood: str  # low, moderate, high
    confidence_score: float  # 0.0 to 1.0
    contributing_factors: List[str]
    period_log_count: int
    avg_cycle_length: Optional[float] = None
    cycle_variability: Optional[float] = None
    is_irregular: bool = False


class HyperandrogenismResponse(BaseModel):
    scan_id: str
    scan_area: str  # face, neck, scalp, abdomen, back
    hirsutism_score: float  # 0.0 to 1.0
    acne_score: float  # 0.0 to 1.0
    alopecia_score: float  # 0.0 to 1.0
    acanthosis_nigricans_score: float  # 0.0 to 1.0
    oily_skin_score: float  # 0.0 to 1.0
    hyperandrogenism_confidence: float  # 0.0 to 1.0
    detected_signs: List[str]


class RotterdamRiskRequest(BaseModel):
    session_id: str


class RotterdamRiskResponse(BaseModel):
    session_id: str
    overall_risk_level: str  # low, moderate, high
    risk_percentage: float  # 0.0 to 100.0
    rotterdam_criteria_met: List[str]  # e.g., ["oligo_anovulation", "hyperandrogenism"]
    criteria_count: int
    detailed_breakdown: Dict[str, Any]
    recommendation: str
