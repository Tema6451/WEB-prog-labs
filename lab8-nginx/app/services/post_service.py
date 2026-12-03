from app.errors import UserNotFoundError
from app.models import Post
from app.repositories.post_repository import PostRepository
from app.repositories.user_repository import UserRepository
from app.schemas import PostWithAuthor


class PostService:
    def __init__(self, post_repo: PostRepository, user_repo: UserRepository):
        self.post_repo = post_repo
        self.user_repo = user_repo

    def create_bulk(self, user_id: int, items: list[dict]) -> list[Post]:
        if self.user_repo.get_by_id(user_id) is None:
            raise UserNotFoundError()
        return self.post_repo.create_bulk(user_id, items)

    def list_posts(self, optimized: bool = True) -> list[PostWithAuthor]:
        posts = self.post_repo.list_with_authors() if optimized else self.post_repo.list_naive()
        return [
            PostWithAuthor(
                id=p.id,
                user_id=p.user_id,
                title=p.title,
                body=p.body,
                created_at=p.created_at,
                author_name=p.author.name,
            )
            for p in posts
        ]

    def get_post(self, post_id: int) -> Post | None:
        return self.post_repo.get_by_id(post_id)

    def delete_post(self, post: Post) -> None:
        self.post_repo.delete(post)