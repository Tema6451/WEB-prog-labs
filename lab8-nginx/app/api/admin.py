from fastapi import APIRouter, Depends

from app.api.deps import require_admin
from app.api.users import get_user_service
from app.models import User
from app.schemas import User as UserSchema
from app.services.user_service import UserService

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/users", response_model=list[UserSchema])
async def list_users(
    service: UserService = Depends(get_user_service),
    admin: User = Depends(require_admin),
):
    return service.get_users()