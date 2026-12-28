from datetime import datetime

import pytest
from flask import url_for

from app.contacts.contacts_model import Contacts, db

CONTACTS_PERMISSION_MATRIX = [
    (
        "contacts.add_contact",
        {},
        {
            "admin_client": (200, None),
            "ro_client": (302, "main.index"),
            "oo_client": (302, "main.index"),
            "coinsurance_hub_user_client": (302, "main.index"),
            "ho_motor_tp_user_client": (302, "main.index"),
            "ro_motor_tp_user_client": (302, "main.index"),
            "client": (302, "users.login_page"),
        },
    ),
    (
        "contacts.view_contact",
        {"contact_id": 1},
        {
            "admin_client": (200, None),
            "ro_client": (200, None),
            "oo_client": (302, "main.index"),
            "coinsurance_hub_user_client": (302, "main.index"),
            "ho_motor_tp_user_client": (302, "main.index"),
            "ro_motor_tp_user_client": (302, "main.index"),
            "client": (302, "users.login_page"),
        },
    ),
    (
        "contacts.edit_contact",
        {"contact_id": 1},
        {
            "admin_client": (200, None),
            "ro_client": (200, None),
            "oo_client": (302, "main.index"),
            "coinsurance_hub_user_client": (302, "main.index"),
            "ho_motor_tp_user_client": (302, "main.index"),
            "ro_motor_tp_user_client": (302, "main.index"),
            "client": (302, "users.login_page"),
        },
    ),
    (
        "contacts.contacts_homepage",
        {},
        {
            "admin_client": (200, None),
            "ro_client": (200, None),
            "oo_client": (200, None),
            "coinsurance_hub_user_client": (200, None),
            "ho_motor_tp_user_client": (200, None),
            "ro_motor_tp_user_client": (200, None),
            "client": (302, "users.login_page"),
        },
    ),
]
USER_FIXTURES = [
    "client",
    "admin_client",
    "ro_client",
    "oo_client",
    "coinsurance_hub_user_client",
    "ho_motor_tp_user_client",
    "ro_motor_tp_user_client",
]


@pytest.fixture
def contacts_factory():
    def create(**kwargs):
        obj = Contacts(
            office_code="140000",
            office_name="RO JAIPUR",
            name="TEST",
            employee_number=44515,
            zone="TEST",
            role="Regional Accountant",
            created_by="TEST",
            **kwargs,
        )

        db.session.add(obj)
        db.session.commit()

        return obj

    return create


@pytest.mark.parametrize(
    "endpoint, kwargs, role_matrix",
    CONTACTS_PERMISSION_MATRIX,
)
@pytest.mark.parametrize(
    "client_fixture",
    USER_FIXTURES,
)
def test_contacts_matrix(
    app,
    request,
    endpoint,
    kwargs,
    role_matrix,
    client_fixture,
    contacts_factory,
):
    client = request.getfixturevalue(client_fixture)
    with app.test_request_context():
        call_kwargs = kwargs.copy()
        if "contact_id" in call_kwargs:
            obj = contacts_factory()

            call_kwargs["contact_id"] = obj.id

        response = client.get(url_for(endpoint, **call_kwargs), follow_redirects=False)

        assert response.status_code == role_matrix[client_fixture][0]

        expected_redirect = role_matrix[client_fixture][1]
        if expected_redirect:
            location = response.headers.get("Location")
            assert location is not None
            assert location.startswith(url_for(expected_redirect))


def test_contacts_add_fail(app, admin_client):
    with app.test_request_context():
        url = url_for("contacts.add_contact")
        response = admin_client.get(url)
        assert response.status_code == 200
        now = datetime.now()
        payload = {
            "office_code": "140000",
            "name": f"test_user{now}",
        }
        response = admin_client.post(url, data=payload, follow_redirects=True)
        contact = Contacts.query.filter_by(name=f"test_user{now}").first()
        assert contact is None

        assert response.request.path == url_for("contacts.add_contact")


def test_contacts_add_success(app, admin_client):
    with app.test_request_context():
        url = url_for("contacts.add_contact")
        response = admin_client.get(url)
        assert response.status_code == 200
        now = datetime.now()
        payload = {
            "office_code": "140000",
            "office_name": "RO JAIPUR TEST",
            "name": f"test_user{now}",
            "employee_number": "12345",
            "zone": "North",
            "role": "Regional Manager-Accounts",
            "mobile_number": "121345",
            "email_address": "test@email.com",
            "designation": "Admin Officer",
        }
        response = admin_client.post(url, data=payload, follow_redirects=True)
        contact = Contacts.query.filter_by(name=f"test_user{now}").first()
        assert contact is not None

        assert response.request.path == url_for(
            "contacts.view_contact", contact_id=contact.id
        )
        assert f"test_user{now}" in response.get_data(as_text=True)


def test_contact_edit_ro_fail(app, ro_client):
    with app.test_request_context():
        now = datetime.now()
        diff_ro_obj = Contacts(
            office_code="100000",
            office_name=f"test_user{now}",
            name="TEST",
            employee_number=44515,
            zone="TEST",
            role="Regional Accountant",
            created_by="TEST",
        )

        db.session.add(diff_ro_obj)
        db.session.commit()

        contact = Contacts.query.filter_by(office_name=f"test_user{now}").first()

        url = url_for("contacts.edit_contact", contact_id=contact.id)
        response = ro_client.get(url)
        assert response.status_code == 404


@pytest.mark.parametrize(
    "client_fixture",
    ["ro_client", "admin_client"],
)
def test_contact_edit_ro_success(app, request, client_fixture, contacts_factory):
    client = request.getfixturevalue(client_fixture)
    with app.test_request_context():
        now = datetime.now()
        contact = contacts_factory()

        url = url_for("contacts.edit_contact", contact_id=contact.id)
        response = client.get(url)

        edit_payload = {
            "office_code": "140000",
            "office_name": "RO JAIPUR TEST",
            "name": f"test_user{now}",
            "employee_number": "12345",
            "zone": "North",  # valid
            "role": "Regional Accountant",  # valid
            "mobile_number": "121345",
            "email_address": "test@email.com",
            "designation": "Admin Officer",
        }
        response = client.post(url, data=edit_payload, follow_redirects=True)

        assert response.request.path == url_for(
            "contacts.view_contact", contact_id=contact.id
        )

        assert f"test_user{now}" in response.get_data(as_text=True)
        assert contact.name == f"test_user{now}"
