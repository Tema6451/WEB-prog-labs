from sqlalchemy.orm import Session

from app.database import engine
from app.models import Post, User


def main() -> None:
    with Session(engine) as session:
        user = session.query(User).filter(User.email == "seed@example.com").first()
        if user is None:
            user = User(name="Seed User", email="seed@example.com", age=30)
            session.add(user)
            session.commit()
            session.refresh(user)
        user.role = "admin"
        session.commit()
        existing = session.query(Post).filter(Post.user_id == user.id).count()
        if existing == 0:
            posts = [
                Post(user_id=user.id, title=f"Post {i}", body=f"Body of post {i}")
                for i in range(2000)
            ]
            session.add_all(posts)
            session.commit()
        print(f"user_id={user.id} role={user.role} posts={session.query(Post).filter(Post.user_id == user.id).count()}")


if __name__ == "__main__":
    main()