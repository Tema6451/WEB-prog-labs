class BusinessError(Exception):
    status_code: int
    error_type: str
    message: str

    def __init__(self, message: str | None = None):
        self.message = message or self.__class__.message
        super().__init__(self.message)


class EmailAlreadyExistsError(BusinessError):
    status_code = 409
    error_type = "conflict"
    message = "Пользователь с таким email уже существует"


class InvalidCredentialsError(BusinessError):
    status_code = 401
    error_type = "unauthorized"
    message = "Неверный email или пароль"

class UserNotFoundError(BusinessError):
    status_code = 404
    error_type = "not_found"
    message = "Пользователь не найден"

class ForbiddenError(BusinessError):
    status_code = 403
    error_type = "forbidden"
    message = "Недостаточно прав для выполнения операции"