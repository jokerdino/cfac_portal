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


from tests.factories_test import create_user


@pytest.fixture
def ro_user(db_session):
    user = create_user(
        username="staff001",
        # email_address="staff@example.com",
        user_type="ro_user",
        ro_code="140000",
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
def oo_user(db_session):
    user = create_user(
        username="dept001",
        # email_address="dept@example.com",
        user_type="oo_user",
        ro_code="140000",
        oo_code="140300",
    )

    db_session.add(user)
    db_session.commit()

    return user


@pytest.fixture
def diff_ro_user(db_session):
    user = create_user(
        username="ro_03",
        # email_address="staff@example.com",
        user_type="ro_user",
        ro_code="030000",
    )

    db_session.add(user)
    db_session.commit()

    return user


@pytest.fixture
def diff_oo_user(db_session):
    user = create_user(
        username="140100",
        # email_address="dept@example.com",
        user_type="oo_user",
        ro_code="140000",
        oo_code="140100",
    )

    db_session.add(user)
    db_session.commit()

    return user


@pytest.fixture
def coinsurance_hub_user(db_session):
    user = create_user(
        username="coins_040051",
        # email_address="dept@example.com",
        user_type="coinsurance_hub_user",
    )

    db_session.add(user)
    db_session.commit()

    return user


@pytest.fixture
def ro_motor_tp_user(db_session):
    user = create_user(
        username="ro_motor_tp_010099",
        # email_address="dept@example.com",
        user_type="ro_motor_tp",
    )

    db_session.add(user)
    db_session.commit()

    return user


@pytest.fixture
def ho_motor_tp_user(db_session):
    user = create_user(
        username="ho_motor_tp",
        # email_address="dept@example.com",
        user_type="ho_motor_tp",
    )

    db_session.add(user)
    db_session.commit()

    return user


@pytest.fixture
def ro_motor_tp_user_client(client, ro_motor_tp_user):

    with client.session_transaction() as session:
        session["_user_id"] = str(ro_motor_tp_user.id)
        session["_fresh"] = True

    return client


@pytest.fixture
def ho_motor_tp_user_client(client, ho_motor_tp_user):

    with client.session_transaction() as session:
        session["_user_id"] = str(ho_motor_tp_user.id)
        session["_fresh"] = True

    return client


@pytest.fixture
def coinsurance_hub_user_client(client, coinsurance_hub_user):

    with client.session_transaction() as session:
        session["_user_id"] = str(coinsurance_hub_user.id)
        session["_fresh"] = True

    return client


@pytest.fixture
def ro_client(client, ro_user):

    with client.session_transaction() as session:
        session["_user_id"] = str(ro_user.id)
        session["_fresh"] = True

    return client


@pytest.fixture
def diff_ro_client(client, diff_ro_user):

    with client.session_transaction() as session:
        session["_user_id"] = str(diff_ro_user.id)
        session["_fresh"] = True

    return client


@pytest.fixture
def admin_client(client, admin_user):

    with client.session_transaction() as session:
        session["_user_id"] = str(admin_user.id)
        session["_fresh"] = True

    return client


@pytest.fixture
def oo_client(client, oo_user):

    with client.session_transaction() as session:
        session["_user_id"] = str(oo_user.id)
        session["_fresh"] = True

    return client


@pytest.fixture
def diff_oo_client(client, diff_oo_user):

    with client.session_transaction() as session:
        session["_user_id"] = str(diff_oo_user.id)
        session["_fresh"] = True

    return client


@pytest.fixture
def url_for_app(app):
    from flask import url_for

    with app.test_request_context():
        return url_for
