import pytest

from expense_tracker import create_app
from expense_tracker.extensions import db
from expense_tracker.models import User

class TestConfig:
    TESTING = True
    SECRET_KEY = "test-secret"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

@pytest.fixture()
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture()
def client(app):
    return app.test_client()

@pytest.fixture()
def user(app):
    # Create a user in the test DB
    u = User(email="test@example.com")
    u.set_password("pw")
    db.session.add(u)
    db.session.commit()
    return u

@pytest.fixture()
def login(client, user):
    """ Helper to long in the default test user. """
    def _login():
        return client.post(
            "/login",
            data={"email": "test@example.com", "password": "pw"},
            follow_redirects = True,
        )
    return _login