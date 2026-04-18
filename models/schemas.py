from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


# ── Enums ─────────────────────────────────────────────────────────────────────

class DietaryPreference(str, Enum):
    vegan = "vegan"
    vegetarian = "vegetarian"
    keto = "keto"
    paleo = "paleo"
    gluten_free = "gluten_free"
    dairy_free = "dairy_free"
    none = "none"


class FitnessGoal(str, Enum):
    weight_loss = "weight_loss"
    muscle_gain = "muscle_gain"
    maintenance = "maintenance"
    endurance = "endurance"
    general_health = "general_health"


class Gender(str, Enum):
    male = "male"
    female = "female"
    other = "other"


# ── Profile ────────────────────────────────────────────────────────────────────

class UserProfileCreate(BaseModel):
    age: int = Field(..., ge=10, le=120)
    gender: Gender
    weight_kg: float = Field(..., gt=0)
    height_cm: float = Field(..., gt=0)
    fitness_goal: FitnessGoal
    dietary_preferences: List[DietaryPreference] = []
    health_conditions: List[str] = Field(default=[], description="e.g. diabetes, PCOS, hypertension")
    allergies: List[str] = Field(default=[], description="e.g. shellfish, peanuts, gluten")
    calorie_target: Optional[int] = Field(None, ge=500, le=10000)


class UserProfileResponse(UserProfileCreate):
    user_id: str


# ── Meal Plan ──────────────────────────────────────────────────────────────────

class MealPlanRequest(BaseModel):
    request: str = Field(..., description="Natural language request, e.g. '3-day low-carb plan for weight loss'")
    days: int = Field(default=1, ge=1, le=7)


class MealPlanResponse(BaseModel):
    plan: dict
    cached: bool = False


# ── Food Log ───────────────────────────────────────────────────────────────────

class FoodLogRequest(BaseModel):
    natural_text: str = Field(..., description="e.g. 'I had oatmeal with blueberries and a coffee'")
    logged_at: Optional[str] = Field(None, description="ISO datetime string, defaults to now")


class FoodLogResponse(BaseModel):
    parsed: dict
    entry_id: str


class FoodLogSummaryResponse(BaseModel):
    date: str
    entries: list
    daily_totals: dict


# ── Q&A ────────────────────────────────────────────────────────────────────────

class QARequest(BaseModel):
    question: str = Field(..., description="e.g. 'Can you make this recipe dairy-free?'")
    context: Optional[str] = Field(None, description="Optional meal/recipe context")


class QAResponse(BaseModel):
    answer: str


# ── Auth ───────────────────────────────────────────────────────────────────────

class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str
