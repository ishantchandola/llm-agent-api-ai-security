
from fastapi import APIRouter, Depends, HTTPException

from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.schemas import AgentChatRequest, AgentChatResponse
from app.services.llm_service import generate_response


router = APIRouter(prefix="/agent", tags=["AI Agent"])


@router.post("/chat", response_model=AgentChatResponse)
async def chat_with_agent(
    request: AgentChatRequest,
    current_user: User = Depends(get_current_user)
):
    try:
        ai_response = await generate_response(request.message)

        return {
            "response": ai_response
        }

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="AI service is currently unavailable"
        )
