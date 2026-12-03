from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import get_db
from app.errors import ForbiddenError
from app.models import User
from app.repositories.post_repository import PostRepository
from app.repositories.user_repository import UserRepository
from app.schemas import BulkPostsCreate, PostRead, PostWithAuthor
from app.services.post_service import PostService

router = APIRouter(prefix="/posts", tags=["posts"])


def get_post_service(db: Session = Depends(get_db)) -> PostService:
    return PostService(PostRepository(db), UserRepository(db))


@router.post("/bulk", response_model=list[PostRead], status_code=status.HTTP_201_CREATED)
async def create_bulk(payload: BulkPostsCreate, service: PostService = Depends(get_post_service)):
    return service.create_bulk(payload.user_id, [p.model_dump() for p in payload.posts])


@router.get("", response_model=list[PostWithAuthor])
async def list_posts(service: PostService = Depends(get_post_service)):
    return service.list_posts(optimized=True)


@router.get("/naive", response_model=list[PostWithAuthor])
async def list_posts_naive(service: PostService = Depends(get_post_service)):
    return service.list_posts(optimized=False)


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(
    post_id: int,
    service: PostService = Depends(get_post_service),
    current_user: User = Depends(get_current_user),
):
    post = service.get_post(post_id)
    if post is None:
        raise HTTPException(status_code=404, detail="Пост не найден")
    if post.user_id != current_user.id and current_user.role != "admin":
        raise ForbiddenError()
    service.delete_post(post)
    return Response(status_code=status.HTTP_204_NO_CONTENT)