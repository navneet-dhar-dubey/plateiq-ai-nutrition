import google.generativeai as genai
import json
from core.config import get_settings

settings = get_settings()
genai.configure(api_key=settings.GEMINI_API_KEY)
model = genai.GenerativeModel(settings.GEMINI_MODEL)


def _build_profile_context(profile: dict) -> str:
    """Converts user profile dict into a readable context string for prompts."""
    if not profile:
        return "No profile available."
    return (
        f"Health Conditions: {', '.join(profile.get('health_conditions', [])) or 'None'}\n"
        f"Allergies: {', '.join(profile.get('allergies', [])) or 'None'}\n"
        f"Dietary Preferences: {', '.join(profile.get('dietary_preferences', [])) or 'None'}\n"
        f"Fitness Goals: {profile.get('fitness_goal', 'General health')}\n"
        f"Daily Calorie Target: {profile.get('calorie_target', 2000)} kcal\n"
        f"Age: {profile.get('age', 'Unknown')}, Gender: {profile.get('gender', 'Unknown')}"
    )


async def generate_meal_plan(profile: dict, request: str, days: int = 1) -> dict:
    """
    Calls Gemini to generate a structured meal plan.
    Returns a JSON-parseable dict with meal plan data.
    """
    profile_ctx = _build_profile_context(profile)
    prompt = f"""
You are an expert nutritionist. Generate a {days}-day personalized meal plan.

USER PROFILE:
{profile_ctx}

USER REQUEST:
{request}

INSTRUCTIONS:
- Strictly respect all allergies and health conditions.
- Each day must have: breakfast, lunch, dinner, and 1-2 snacks.
- Include nutritional info per meal: calories, protein (g), carbs (g), fat (g), fiber (g).
- Provide a brief preparation note for each meal.
- Return ONLY valid JSON. No markdown. No explanations outside the JSON.

JSON FORMAT:
{{
  "days": [
    {{
      "day": 1,
      "meals": {{
        "breakfast": {{
          "name": "...",
          "ingredients": ["..."],
          "prep_note": "...",
          "nutrition": {{"calories": 0, "protein": 0, "carbs": 0, "fat": 0, "fiber": 0}}
        }},
        "lunch": {{ ... }},
        "dinner": {{ ... }},
        "snacks": [{{ "name": "...", "nutrition": {{ ... }} }}]
      }},
      "daily_totals": {{"calories": 0, "protein": 0, "carbs": 0, "fat": 0, "fiber": 0}}
    }}
  ],
  "summary": "Brief overview of the plan."
}}
"""
    response = model.generate_content(prompt)
    raw = response.text.strip().strip("```json").strip("```").strip()
    return json.loads(raw)


async def parse_food_log(natural_text: str) -> dict:
    """
    Takes a natural language food description and returns structured nutritional data.
    E.g. "I had a bowl of oatmeal with blueberries and a coffee for breakfast"
    """
    prompt = f"""
You are a nutrition expert. Parse this food log entry and return structured JSON.

FOOD LOG: "{natural_text}"

Return ONLY valid JSON. No markdown.

{{
  "meal_type": "breakfast | lunch | dinner | snack",
  "items": [
    {{
      "name": "...",
      "estimated_quantity": "...",
      "nutrition": {{"calories": 0, "protein": 0, "carbs": 0, "fat": 0, "fiber": 0}}
    }}
  ],
  "total_nutrition": {{"calories": 0, "protein": 0, "carbs": 0, "fat": 0, "fiber": 0}},
  "confidence": "high | medium | low"
}}
"""
    response = model.generate_content(prompt)
    raw = response.text.strip().strip("```json").strip("```").strip()
    return json.loads(raw)


async def answer_nutrition_question(question: str, profile: dict, context: str = "") -> str:
    """
    Answers a freeform nutrition/meal question from the user.
    Optional context can be a meal plan or recipe string.
    """
    profile_ctx = _build_profile_context(profile)
    prompt = f"""
You are a knowledgeable and friendly nutritionist AI.

USER PROFILE:
{profile_ctx}

{"CONTEXT (current meal/recipe):" + context if context else ""}

USER QUESTION:
{question}

Answer clearly, concisely, and in a helpful tone. Focus on the user's specific health conditions and goals.
"""
    response = model.generate_content(prompt)
    return response.text.strip()
