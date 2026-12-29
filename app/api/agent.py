
from fastapi import APIRouter, Depends, HTTPException, Request

from app.core.dependencies import get_current_user
from app.core.limiter import limiter
from app.models.user import User
from app.models.schemas import AgentChatRequest, AgentChatResponse
from app.services.llm_service import generate_response


router = APIRouter(prefix="/agent", tags=["AI Agent"])


@router.post("/chat", response_model=AgentChatResponse)
@limiter.limit("10/minute")
async def chat_with_agent(
    request: Request,
    chat_request: AgentChatRequest,
    current_user: User = Depends(get_current_user)
):
    try:
        ai_response = await generate_response(chat_request.message)

        return {
            "response": ai_response
        }

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="AI service is currently unavailable"
        )
