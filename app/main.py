
from fastapi import FastAPI, Request
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from app.core.limiter import limiter
from app.api.auth import router as auth_router
from app.api.admin import router as admin_router
from app.api.users import router as users_router
from app.api.agent import router as agent_router
from app.api.conversations import router as conversations_router


app = FastAPI(
    title="LLM Agent API & AI Security Assessment",
    description="LLM Agent API and AI Security Testing Project",
    version="1.0.0"
)

app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)


@app.middleware("http")
async def add_rate_limit_headers(request: Request, call_next):
    response = await call_next(request)
    return response


app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(users_router)
app.include_router(agent_router)
app.include_router(conversations_router)


@app.get("/")
def home():
    return {
        "message": "LLM Agent API & AI Security Assessment",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
