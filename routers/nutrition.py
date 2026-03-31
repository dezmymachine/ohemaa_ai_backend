from fastapi import APIRouter
from models.schemas import NutritionRequest, NutritionResponse
from services.nutrition_db import recommend

router = APIRouter()


@router.post("/recommend", response_model=NutritionResponse)
def get_recommendation(body: NutritionRequest):
    result = recommend(body.food_query)
    return NutritionResponse(**result)
