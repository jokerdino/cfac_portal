import pytest

from config import TestConfig
from extensions import db
from server import create_app


@pytest.fixture(scope="function")
def app():
    """Create a fresh Flask application and database for each test."""

    flask_app = create_app(config_class=TestConfig)

    with flask_app.app_context():
        db.create_all()

        yield flask_app

        db.session.remove()
        db.drop_all()


@pytest.fixture(scope="function")
def client(app):
    """Flask test client."""

    return app.test_client()


@pytest.fixture(scope="function")
def db_session(app):
    """Provide database session for tests."""

    with app.app_context():
        yield db.session

        db.session.rollback()


from tests.factories import create_user


@pytest.fixture
def staff_user(db_session):
    user = create_user(
        username="staff001",
        # email_address="staff@example.com",
        user_type="ro_user",
    )

    db_session.add(user)
    db_session.commit()

    return user


@pytest.fixture
def admin_user(db_session):
    user = create_user(
        username="admin001",
        #    email_address="admin@example.com",
        user_type="admin",
    )

    db_session.add(user)
    db_session.commit()

    return user


@pytest.fixture
def dept_user(db_session):
    user = create_user(
        username="dept001",
        # email_address="dept@example.com",
        user_type="oo_user",
    )

    db_session.add(user)
    db_session.commit()

    return user


@pytest.fixture
def authenticated_client(client, staff_user):

    with client.session_transaction() as session:
        session["_user_id"] = str(staff_user.id)
        session["_fresh"] = True

    return client


@pytest.fixture
def admin_client(client, admin_user):

    with client.session_transaction() as session:
        session["_user_id"] = str(admin_user.id)
        session["_fresh"] = True

    return client


@pytest.fixture
def url_for_app(app):
    from flask import url_for

    with app.test_request_context():
        return url_for
