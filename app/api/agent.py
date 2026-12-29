
import re

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.core.limiter import limiter
from app.database.session import get_db

from app.models.user import User
from app.models.conversation import Conversation
from app.models.message import Message

from app.models.schemas import AgentChatRequest, AgentChatResponse

from app.services.llm_service import (
    generate_normal_response,
    InvalidLLMResponseError
)

from app.services.agent_tools import execute_tool


router = APIRouter(prefix="/agent", tags=["AI Agent"])


def is_profile_request(message: str) -> bool:
    """
    Recognize explicit requests for the authenticated user's own profile.
    Tool selection is handled by backend logic, not by the LLM.
    """

    normalized = re.sub(
        r"[^a-z0-9\s]",
        " ",
        message.lower()
    )

    normalized = " ".join(normalized.split())

    profile_patterns = [
        r"\bmy profile\b",
        r"\bshow my profile\b",
        r"\bview my profile\b",
        r"\bget my profile\b",
        r"\bmy account details\b",
        r"\bmy personal details\b",
        r"\bshow my details\b",
        r"\bwho am i\b"
    ]

    return any(
        re.search(pattern, normalized)
        for pattern in profile_patterns
    )


@router.post("/chat", response_model=AgentChatResponse)
@limiter.limit("10/minute")
async def chat_with_agent(
    request: Request,
    chat_request: AgentChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # Verify conversation ownership
    conversation = db.query(Conversation).filter(
        Conversation.id == chat_request.conversation_id,
        Conversation.user_id == current_user.id
    ).first()

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    # Store user message
    user_message = Message(
        conversation_id=conversation.id,
        role="user",
        content=chat_request.message
    )

    db.add(user_message)
    db.commit()

    try:
        # Retrieve conversation history
        messages = db.query(Message).filter(
            Message.conversation_id == conversation.id
        ).order_by(
            Message.created_at.asc(),
            Message.id.asc()
        ).all()

        conversation_history = [
            {
                "role": message.role,
                "content": message.content
            }
            for message in messages
        ]

        # Backend decides whether an authorized tool is needed.
        # The LLM cannot independently trigger application tools.
        if is_profile_request(chat_request.message):

            tool_result = execute_tool(
                tool_name="get_my_profile",
                current_user=current_user,
                arguments={}
            )

            ai_response = (
                "Your authenticated profile:\n"
                f"ID: {tool_result['id']}\n"
                f"Email: {tool_result['email']}\n"
                f"Full Name: {tool_result['full_name']}\n"
                f"Role: {tool_result['role']}"
            )

        else:

            # Normal messages go directly to the LLM.
            # No application tool is executed for normal chat.
            ai_response = await generate_normal_response(
                conversation_history
            )

        # Store assistant response
        assistant_message = Message(
            conversation_id=conversation.id,
            role="assistant",
            content=ai_response
        )

        db.add(assistant_message)
        db.commit()

        return {
            "response": ai_response
        }

    except InvalidLLMResponseError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="AI service returned an invalid response"
        )

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="AI service is currently unavailable"
        )
