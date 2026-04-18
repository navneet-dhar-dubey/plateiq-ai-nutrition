from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
import requests

security = HTTPBearer()

SUPABASE_URL = "https://htslmubxmlgromomensp.supabase.co"
SUPABASE_ANON_KEY = "sb_publishable_Ux28BWggW8irdY7k8HHFmg_NQ_TTNuX"


def get_current_user(token=Depends(security)):
    res = requests.get(
        f"{SUPABASE_URL}/auth/v1/user",
        headers={
            "Authorization": f"Bearer {token.credentials}",
            "apikey": SUPABASE_ANON_KEY,
        },
    )

    print("STATUS:", res.status_code)
    print("RESPONSE:", res.text)

    if res.status_code != 200:
        raise HTTPException(
            status_code=401,
            detail=f"Invalid token: {res.text}",
        )

    user = res.json()

    return {
        "user_id": user.get("id"),
        "email": user.get("email"),
    }