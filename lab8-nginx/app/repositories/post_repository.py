from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.models import Post


class PostRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_bulk(self, user_id: int, items: list[dict]) -> list[Post]:
        posts = [Post(user_id=user_id, **item) for item in items]
        self.db.add_all(posts)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise
        for post in posts:
            self.db.refresh(post)
        return posts

    def list_with_authors(self) -> list[Post]:
        stmt = select(Post).options(selectinload(Post.author))
        return list(self.db.scalars(stmt).all())

    def list_naive(self) -> list[Post]:
        posts = list(self.db.scalars(select(Post)).all())
        for post in posts:
            _ = post.author.name
        return posts

    def get_by_id(self, post_id: int) -> Post | None:
        return self.db.get(Post, post_id)

    def delete(self, post: Post) -> None:
        self.db.delete(post)
        self.db.commit()