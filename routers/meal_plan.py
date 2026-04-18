import hashlib
from fastapi import APIRouter, Depends, HTTPException, status
from core.auth import get_current_user
from models.schemas import MealPlanRequest, MealPlanResponse
from services import supabase_service, gemini_service
from services.cache import cache_get, cache_set

router = APIRouter()


def _plan_cache_key(user_id: str, request: str, days: int) -> str:
    hash_input = f"{user_id}:{request.lower().strip()}:{days}"
    return "meal_plan:" + hashlib.md5(hash_input.encode()).hexdigest()


@router.post("/generate", response_model=MealPlanResponse, summary="Generate AI meal plan")
async def generate_meal_plan(
    body: MealPlanRequest,
    current_user: dict = Depends(get_current_user),
):
    """
    Generates a personalized meal plan using Gemini.
    Results are cached in Redis for identical requests.
    """
    user_id = current_user["user_id"]
    cache_key = _plan_cache_key(user_id, body.request, body.days)

    # 1. Check Redis cache
    cached = await cache_get(cache_key)
    if cached:
        return MealPlanResponse(plan=cached, cached=True)

    # 2. Fetch user profile from Supabase
    profile = await supabase_service.get_user_profile(user_id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please set up your health profile before generating a meal plan.",
        )

    # 3. Call Gemini AI
    try:
        plan = await gemini_service.generate_meal_plan(profile, body.request, body.days)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"AI generation failed: {str(e)}")

    # 4. Cache the result
    await cache_set(cache_key, plan)

    # 5. Persist to Supabase
    await supabase_service.save_meal_plan(user_id, plan)

    return MealPlanResponse(plan=plan, cached=False)


@router.get("/history", summary="Get past meal plans")
async def get_meal_plan_history(
    limit: int = 10,
    current_user: dict = Depends(get_current_user),
):
    """Returns the user's previously generated meal plans (most recent first)."""
    user_id = current_user["user_id"]
    plans = await supabase_service.get_meal_plans(user_id, limit)
    return {"plans": plans, "count": len(plans)}
