from unittest.mock import MagicMock

import pytest

from app.errors import EmailAlreadyExistsError
from app.models import User
from app.schemas import UserCreate, UserUpdate
from app.services.user_service import UserService


@pytest.fixture()
def mock_repo():
    return MagicMock()


@pytest.fixture()
def service(mock_repo):
    return UserService(mock_repo)


def test_create_user_success(service, mock_repo):
    payload = UserCreate(name="Artem", email="artem@example.com", age=20)
    mock_repo.get_by_email.return_value = None
    expected_user = User(id=1, name="Artem", email="artem@example.com", age=20)
    mock_repo.create.return_value = expected_user

    result = service.create_user(payload)

    assert result.id == 1
    assert result.email == "artem@example.com"
    mock_repo.get_by_email.assert_called_once_with("artem@example.com")
    mock_repo.create.assert_called_once()


def test_create_user_duplicate_email_raises(service, mock_repo):
    payload = UserCreate(name="Artem", email="artem@example.com", age=20)
    mock_repo.get_by_email.return_value = User(id=1, name="Other", email="artem@example.com", age=30)

    with pytest.raises(EmailAlreadyExistsError):
        service.create_user(payload)

    mock_repo.create.assert_not_called()


def test_get_user_exists(service, mock_repo):
    expected = User(id=1, name="Artem", email="artem@example.com", age=20)
    mock_repo.get_by_id.return_value = expected

    result = service.get_user(1)

    assert result is expected
    mock_repo.get_by_id.assert_called_once_with(1)


def test_get_user_not_found(service, mock_repo):
    mock_repo.get_by_id.return_value = None

    result = service.get_user(999)

    assert result is None


def test_get_users_returns_list(service, mock_repo):
    users = [User(id=1, name="A", email="a@e.com", age=20)]
    mock_repo.get_all.return_value = users

    result = service.get_users()

    assert result == users


def test_update_user_success(service, mock_repo):
    existing = User(id=1, name="Old", email="old@e.com", age=20)
    mock_repo.get_by_id.return_value = existing
    mock_repo.get_by_email.return_value = None
    updated = User(id=1, name="New", email="new@e.com", age=25)
    mock_repo.update.return_value = updated

    result = service.update_user(1, UserUpdate(name="New", email="new@e.com", age=25))

    assert result.email == "new@e.com"


def test_update_user_not_found(service, mock_repo):
    mock_repo.get_by_id.return_value = None

    result = service.update_user(999, UserUpdate(name="Test", email="x@e.com", age=20))

    assert result is None
    mock_repo.update.assert_not_called()


def test_update_user_duplicate_email_from_other_user(service, mock_repo):
    existing = User(id=1, name="Aa", email="a@e.com", age=20)
    other = User(id=2, name="Bb", email="b@e.com", age=30)
    mock_repo.get_by_id.return_value = existing
    mock_repo.get_by_email.return_value = other

    with pytest.raises(EmailAlreadyExistsError):
        service.update_user(1, UserUpdate(name="Aa", email="b@e.com", age=20))


def test_update_user_same_email_no_conflict(service, mock_repo):
    existing = User(id=1, name="Aa", email="a@e.com", age=20)
    mock_repo.get_by_id.return_value = existing
    mock_repo.get_by_email.return_value = existing
    mock_repo.update.return_value = existing

    result = service.update_user(1, UserUpdate(name="Aa", email="a@e.com", age=21))

    assert result is existing


def test_delete_user_success(service, mock_repo):
    existing = User(id=1, name="A", email="a@e.com", age=20)
    mock_repo.get_by_id.return_value = existing

    result = service.delete_user(1)

    assert result is True
    mock_repo.delete.assert_called_once_with(existing)


def test_delete_user_not_found(service, mock_repo):
    mock_repo.get_by_id.return_value = None

    result = service.delete_user(999)

    assert result is False
    mock_repo.delete.assert_not_called()