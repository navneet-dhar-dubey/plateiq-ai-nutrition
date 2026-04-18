from fastapi import APIRouter, Depends
from core.auth import get_current_user
from models.schemas import AuthResponse

router = APIRouter()


@router.get("/me", response_model=dict, summary="Get current authenticated user info")
async def get_me(current_user: dict = Depends(get_current_user)):
    """
    Validates the Supabase JWT token and returns basic user info.
    Signup and login are handled directly by Supabase on the frontend.
    """
    return {
        "user_id": current_user["user_id"],
        "email": current_user["email"],
        "message": "Token is valid",
    }
