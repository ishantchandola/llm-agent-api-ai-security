from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.admin import router as admin_router
from app.api.users import router as users_router
from app.api.agent import router as agent_router
from app.api.conversations import router as conversations_router


app = FastAPI(
    title="LLM Agent API Security Assessment",
    description="AI Agent API Security Testing Project",
    version="1.0.0"
)

app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(users_router)
app.include_router(agent_router)
app.include_router(conversations_router)


@app.get("/")
def home():
    return {
        "message": "LLM Agent API Security Assessment",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
