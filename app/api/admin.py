from fastapi import APIRouter, Depends

from app.core.dependencies import require_admin
from app.models.user import User


router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/dashboard")
def admin_dashboard(
    current_admin: User = Depends(require_admin)
):
    return {
        "message": "Welcome to Admin Dashboard",
        "admin_id": current_admin.id,
        "admin_email": current_admin.email,
        "role": current_admin.role
    }
