import pytest
from app import create_app


@pytest.fixture()
def app():
    app = create_app()
    app.config.update(TESTING=True)
    yield app


@pytest.fixture()
def client(app):
    with app.test_client() as client:
        yield client



@pytest.fixture(autouse=True)
def clear_caches():
    """The routes cache responses in memory, so start each test with empty caches."""
    from app import summary_data
    from app.routes import news, stocks

    for cache in (news._NEWS_CACHE, stocks._CACHE, summary_data._CACHE):
        cache.clear()
