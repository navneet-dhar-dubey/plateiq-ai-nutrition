from supabase import create_client, Client
from core.config import get_settings

settings = get_settings()

_supabase: Client = None


def get_supabase() -> Client:
    global _supabase
    if _supabase is None:
        _supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)
    return _supabase


async def get_user_profile(user_id: str) -> dict | None:
    db = get_supabase()
    result = db.table("user_profiles").select("*").eq("user_id", user_id).single().execute()
    return result.data


async def upsert_user_profile(user_id: str, profile_data: dict) -> dict:
    db = get_supabase()
    data = {"user_id": user_id, **profile_data}
    result = db.table("user_profiles").upsert(data).execute()
    return result.data[0]


async def save_meal_plan(user_id: str, plan: dict) -> dict:
    db = get_supabase()
    result = db.table("meal_plans").insert({"user_id": user_id, "plan": plan}).execute()
    return result.data[0]


async def get_meal_plans(user_id: str, limit: int = 10) -> list:
    db = get_supabase()
    result = (
        db.table("meal_plans")
        .select("*")
        .eq("user_id", user_id)
        .order("created_at", desc=True)
        .limit(limit)
        .execute()
    )
    return result.data


async def log_food_entry(user_id: str, entry: dict) -> dict:
    db = get_supabase()
    result = db.table("food_logs").insert({"user_id": user_id, **entry}).execute()
    return result.data[0]


async def get_food_logs(user_id: str, date: str) -> list:
    db = get_supabase()
    result = (
        db.table("food_logs")
        .select("*")
        .eq("user_id", user_id)
        .gte("logged_at", f"{date}T00:00:00")
        .lte("logged_at", f"{date}T23:59:59")
        .execute()
    )
    return result.data
