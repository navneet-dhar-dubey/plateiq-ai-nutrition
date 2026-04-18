from fastapi import APIRouter, Depends, HTTPException, status
from core.auth import get_current_user
from models.schemas import UserProfileCreate, UserProfileResponse
from services import supabase_service
from services.cache import cache_get, cache_set, cache_delete

router = APIRouter()


def _profile_cache_key(user_id: str) -> str:
    return f"profile:{user_id}"


@router.get("/", response_model=UserProfileResponse, summary="Get user profile")
async def get_profile(current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]

    # Check cache first
    cached = await cache_get(_profile_cache_key(user_id))
    if cached:
        return cached

    profile = await supabase_service.get_user_profile(user_id)
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found. Please create one.")

    await cache_set(_profile_cache_key(user_id), profile, ttl=300)
    return profile


@router.post("/", response_model=UserProfileResponse, summary="Create or update user profile")
async def upsert_profile(
    body: UserProfileCreate,
    current_user: dict = Depends(get_current_user),
):
    user_id = current_user["user_id"]
    profile_data = body.model_dump()
    saved = await supabase_service.upsert_user_profile(user_id, profile_data)

    # Invalidate cache so next GET fetches fresh data
    await cache_delete(_profile_cache_key(user_id))

    return saved
