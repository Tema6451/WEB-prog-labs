from app.errors import EmailAlreadyExistsError
from app.models import User
from app.repositories.user_repository import UserRepository
from app.schemas import UserCreate, UserUpdate


class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    def create_user(self, data: UserCreate) -> User:
        if self.repo.get_by_email(data.email) is not None:
            raise EmailAlreadyExistsError()
        return self.repo.create(data.model_dump())

    def get_user(self, user_id: int) -> User | None:
        return self.repo.get_by_id(user_id)

    def get_users(self) -> list[User]:
        return self.repo.get_all()

    def update_user(self, user_id: int, data: UserUpdate) -> User | None:
        user = self.repo.get_by_id(user_id)
        if user is None:
            return None
        existing = self.repo.get_by_email(data.email)
        if existing is not None and existing.id != user_id:
            raise EmailAlreadyExistsError()
        return self.repo.update(user, data.model_dump())

    def delete_user(self, user_id: int) -> bool:
        user = self.repo.get_by_id(user_id)
        if user is None:
            return False
        self.repo.delete(user)
        return True