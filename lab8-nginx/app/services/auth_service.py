from app.errors import EmailAlreadyExistsError, InvalidCredentialsError
from app.models import User
from app.repositories.user_repository import UserRepository
from app.schemas import UserRegister
from app.security import create_access_token, hash_password, verify_password


class AuthService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    def register(self, data: UserRegister) -> User:
        if self.repo.get_by_email(data.email) is not None:
            raise EmailAlreadyExistsError()
        payload = data.model_dump()
        password = payload.pop("password")
        payload["hashed_password"] = hash_password(password)
        return self.repo.create(payload)

    def authenticate(self, email: str, password: str) -> User:
        user = self.repo.get_by_email(email)
        if user is None or user.hashed_password is None:
            raise InvalidCredentialsError()
        if not verify_password(password, user.hashed_password):
            raise InvalidCredentialsError()
        return user

    def issue_token(self, user: User) -> str:
        return create_access_token(user.id)