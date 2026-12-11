"""Pytest fixtures for the WeKnora test suite."""
import pytest
from app.factory import create_app
from app.models.base import db as _db


@pytest.fixture(scope="session")
def app():
    app = create_app(config_override={
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "TESTING": True,
    })
    with app.app_context():
        _db.create_all()
        yield app
        _db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def db(app):
    with app.app_context():
        yield _db
        _db.session.rollback()
