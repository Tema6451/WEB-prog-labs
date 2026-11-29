_users: dict[int, dict] = {}
_next_id: int = 1


def create_user(data: dict) -> dict:
    global _next_id
    user = {"id": _next_id, **data}
    _users[_next_id] = user
    _next_id += 1
    return user


def get_user(user_id: int) -> dict | None:
    return _users.get(user_id)


def list_users() -> list[dict]:
    return list(_users.values())


def update_user(user_id: int, data: dict) -> dict | None:
    if user_id not in _users:
        return None
    user = {"id": user_id, **data}
    _users[user_id] = user
    return user


def delete_user(user_id: int) -> bool:
    if user_id not in _users:
        return False
    del _users[user_id]
    return True


def find_by_email(email: str) -> dict | None:
    for user in _users.values():
        if user["email"].lower() == email.lower():
            return user
    return None