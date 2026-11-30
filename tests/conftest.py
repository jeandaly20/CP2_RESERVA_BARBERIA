import pytest

from app import create_app


@pytest.fixture
def basica():
    return create_app("basica").test_client()


@pytest.fixture
def premium():
    return create_app("premium").test_client()
