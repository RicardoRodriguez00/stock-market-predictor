import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.api.auth import get_db
from app.database import Base
from app.main import app
from app.models.user import User
from app.services.login_throttle import (
    FAILURE_WINDOW_SECONDS,
    LOCKOUT_SECONDS,
    MAX_FAILED_ATTEMPTS,
    LoginLockedError,
    check_login_allowed,
    record_failed_login,
    record_successful_login,
)

client = TestClient(app)

DEMO_EMAIL = "investor@example.com"
DEMO_PASSWORD = "SecurePass123!"


@pytest.fixture(autouse=True)
def isolated_auth_database():
    """Provide an isolated database for login lockout API tests."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine, tables=[User.__table__])

    def override_get_db():
        with Session(engine) as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    try:
        yield
    finally:
        app.dependency_overrides.pop(get_db, None)
        engine.dispose()


def _login(password: str, email: str = DEMO_EMAIL):
    return client.post("/auth/login", json={"email": email, "password": password})


def test_failed_attempts_below_limit_still_return_unauthorized():
    for _ in range(MAX_FAILED_ATTEMPTS - 1):
        assert _login("wrong-password").status_code == 401

    assert _login(DEMO_PASSWORD).status_code == 200


def test_account_is_locked_after_repeated_failures():
    for _ in range(MAX_FAILED_ATTEMPTS):
        assert _login("wrong-password").status_code == 401

    response = _login("wrong-password")

    assert response.status_code == 429
    assert response.json()["detail"] == (
        "Too many failed login attempts. Try again later."
    )
    assert int(response.headers["Retry-After"]) > 0


def test_locked_account_rejects_correct_password():
    for _ in range(MAX_FAILED_ATTEMPTS):
        _login("wrong-password")

    response = _login(DEMO_PASSWORD)

    assert response.status_code == 429
    assert "access_token" not in response.json()


def test_lockout_applies_regardless_of_email_case_or_spacing():
    for _ in range(MAX_FAILED_ATTEMPTS):
        _login("wrong-password")

    assert _login(DEMO_PASSWORD, email="  INVESTOR@example.com ").status_code == 429


def test_lockout_does_not_affect_other_accounts():
    for _ in range(MAX_FAILED_ATTEMPTS):
        _login("wrong-password", email="someone-else@example.com")

    assert _login(DEMO_PASSWORD).status_code == 200


def test_successful_login_resets_failure_count():
    for _ in range(MAX_FAILED_ATTEMPTS - 1):
        _login("wrong-password")
    assert _login(DEMO_PASSWORD).status_code == 200

    for _ in range(MAX_FAILED_ATTEMPTS - 1):
        assert _login("wrong-password").status_code == 401

    assert _login(DEMO_PASSWORD).status_code == 200


def test_lockout_expires_after_lockout_period():
    start = 1_000.0
    for _ in range(MAX_FAILED_ATTEMPTS):
        record_failed_login(DEMO_EMAIL, current_time=start)

    with pytest.raises(LoginLockedError):
        check_login_allowed(DEMO_EMAIL, current_time=start + LOCKOUT_SECONDS - 1)

    check_login_allowed(DEMO_EMAIL, current_time=start + LOCKOUT_SECONDS)


def test_old_failures_outside_window_are_not_counted():
    start = 1_000.0
    for _ in range(MAX_FAILED_ATTEMPTS - 1):
        record_failed_login(DEMO_EMAIL, current_time=start)

    later = start + FAILURE_WINDOW_SECONDS + 1
    record_failed_login(DEMO_EMAIL, current_time=later)

    check_login_allowed(DEMO_EMAIL, current_time=later)


def test_record_successful_login_clears_lockout():
    for _ in range(MAX_FAILED_ATTEMPTS):
        record_failed_login(DEMO_EMAIL, current_time=1_000.0)

    record_successful_login(DEMO_EMAIL)

    check_login_allowed(DEMO_EMAIL, current_time=1_000.0)
