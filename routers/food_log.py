from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from core.auth import get_current_user
from models.schemas import FoodLogRequest, FoodLogResponse, FoodLogSummaryResponse
from services import supabase_service, gemini_service

router = APIRouter()


@router.post("/", response_model=FoodLogResponse, summary="Log food via natural language")
async def log_food(
    body: FoodLogRequest,
    current_user: dict = Depends(get_current_user),
):
    """
    Accepts a natural language food description.
    Gemini parses it into structured nutritional data and saves it.

    Example: "I had a bowl of oatmeal with blueberries and a black coffee for breakfast"
    """
    user_id = current_user["user_id"]

    # Parse with Gemini
    try:
        parsed = await gemini_service.parse_food_log(body.natural_text)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"Parsing failed: {str(e)}")

    logged_at = body.logged_at or datetime.now(timezone.utc).isoformat()

    # Save to Supabase
    entry = await supabase_service.log_food_entry(
        user_id,
        {
            "natural_text": body.natural_text,
            "parsed_data": parsed,
            "logged_at": logged_at,
        },
    )

    return FoodLogResponse(parsed=parsed, entry_id=str(entry.get("id", "")))


@router.get("/{date}", response_model=FoodLogSummaryResponse, summary="Get food log for a date")
async def get_food_log(
    date: str,  # Format: YYYY-MM-DD
    current_user: dict = Depends(get_current_user),
):
    """
    Returns all food entries for a given date with aggregated daily nutritional totals.
    Date format: YYYY-MM-DD
    """
    user_id = current_user["user_id"]
    entries = await supabase_service.get_food_logs(user_id, date)

    # Aggregate daily totals
    totals = {"calories": 0, "protein": 0, "carbs": 0, "fat": 0, "fiber": 0}
    for entry in entries:
        nutrition = entry.get("parsed_data", {}).get("total_nutrition", {})
        for key in totals:
            totals[key] += nutrition.get(key, 0)

    return FoodLogSummaryResponse(
        date=date,
        entries=entries,
        daily_totals={k: round(v, 1) for k, v in totals.items()},
    )
