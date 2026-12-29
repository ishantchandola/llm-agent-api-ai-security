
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
    generate_agent_intent,
    InvalidLLMResponseError
)

from app.services.agent_tools import execute_tool


router = APIRouter(prefix="/agent", tags=["AI Agent"])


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

        # Ask LLM to propose an intent
        intent = await generate_agent_intent(
            conversation_history
        )

        # Handle normal AI response
        if intent.tool_name is None:

            if intent.arguments:
                raise ValueError("Unexpected arguments")

            ai_response = intent.response

        else:

            # Execute only backend-allowlisted tools
            tool_result = execute_tool(
                tool_name=intent.tool_name,
                current_user=current_user,
                arguments=intent.arguments
            )

            # Backend-generated response
            if intent.tool_name == "get_my_profile":

                ai_response = (
                    "Your authenticated profile:\n"
                    f"ID: {tool_result['id']}\n"
                    f"Email: {tool_result['email']}\n"
                    f"Full Name: {tool_result['full_name']}\n"
                    f"Role: {tool_result['role']}"
                )

            else:
                raise ValueError("Unsupported tool")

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

    except ValueError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or unauthorized tool request"
        )

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="AI service is currently unavailable"
        )
