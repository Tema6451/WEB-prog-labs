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