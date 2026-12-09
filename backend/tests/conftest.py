import pytest

from app.services.login_throttle import reset_login_attempts


@pytest.fixture(autouse=True)
def reset_login_lockout_state():
    """Keep failed-login counts from leaking between tests."""
    reset_login_attempts()
    yield
    reset_login_attempts()
