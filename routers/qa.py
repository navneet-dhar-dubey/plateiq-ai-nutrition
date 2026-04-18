from fastapi import APIRouter, Depends, HTTPException, status
from core.auth import get_current_user
from models.schemas import QARequest, QAResponse
from services import supabase_service, gemini_service

router = APIRouter()


@router.post("/", response_model=QAResponse, summary="Ask a nutrition question")
async def ask_question(
    body: QARequest,
    current_user: dict = Depends(get_current_user),
):
    """
    Ask any nutrition or meal-related question. Optionally pass a meal/recipe as context.

    Examples:
    - "Can you make this recipe dairy-free?"
    - "Why is this meal good for my high cholesterol?"
    - "How much protein should I eat after a workout?"
    """
    user_id = current_user["user_id"]

    profile = await supabase_service.get_user_profile(user_id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please set up your health profile first for personalized answers.",
        )

    try:
        answer = await gemini_service.answer_nutrition_question(
            body.question, profile, context=body.context or ""
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"AI error: {str(e)}")

    # Persist Q&A to Supabase (fire-and-forget)
    try:
        db = supabase_service.get_supabase()
        db.table("qa_history").insert({
            "user_id": user_id,
            "question": body.question,
            "answer": answer,
            "context": body.context,
        }).execute()
    except Exception:
        pass  # Non-critical

    return QAResponse(answer=answer)


@router.get("/history", summary="Get past Q&A history")
async def get_qa_history(
    limit: int = 20,
    current_user: dict = Depends(get_current_user),
):
    """Returns the user's past questions and answers (most recent first)."""
    user_id = current_user["user_id"]
    db = supabase_service.get_supabase()
    result = (
        db.table("qa_history")
        .select("*")
        .eq("user_id", user_id)
        .order("asked_at", desc=True)
        .limit(limit)
        .execute()
    )
    return {"history": result.data, "count": len(result.data)}
