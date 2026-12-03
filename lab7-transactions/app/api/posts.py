from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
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