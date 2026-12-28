from datetime import date, datetime

import pytest
from flask import url_for

from app.auditor_certificate.model import AuditorCertificate, db

ADMIN_ENDPOINTS = [
    ("auditor_certificate.auditor_certificate_add", {}),
    ("auditor_certificate.auditor_certificate_list", {}),
    ("auditor_certificate.auditor_certificate_view", {"id": 1}),
    ("auditor_certificate.auditor_certificate_edit", {"id": 1}),
]


@pytest.fixture
def auditor_certificate_factory():
    def create(**kwargs):
        obj = AuditorCertificate(
            ro_code="140000",
            ro_name="Original Name",
            purpose="Original Purpose",
            date_of_request=date(2026, 1, 1),
            created_by="TEST",
            **kwargs,
        )
        db.session.add(obj)
        db.session.commit()
        return obj

    return create


@pytest.mark.parametrize("endpoint, kwargs", ADMIN_ENDPOINTS)
@pytest.mark.parametrize(
    "client_fixture, expected_status, expected_redirect",
    [
        ("admin_client", 200, None),
        ("ro_client", 302, "main.index"),
        (
            "oo_client",
            302,
            "main.index",
        ),
        ("coinsurance_hub_user_client", 302, "main.index"),
        ("ho_motor_tp_user_client", 302, "main.index"),
        ("ro_motor_tp_user_client", 302, "main.index"),
        (
            "client",
            302,
            "users.login_page",
        ),
    ],
)
def test_audit_certificate_admin_matrix(
    app,
    request,
    endpoint,
    kwargs,
    client_fixture,
    expected_status,
    expected_redirect,
    auditor_certificate_factory,
):
    client = request.getfixturevalue(client_fixture)
    with app.test_request_context():
        call_kwargs = kwargs.copy()
        if "id" in call_kwargs:
            obj = auditor_certificate_factory()
            # db.session.add(obj)
            #  db.session.commit()
            call_kwargs["id"] = obj.id

        response = client.get(
            url_for(endpoint, **call_kwargs),
            follow_redirects=False,
        )
        assert response.status_code == expected_status

        if expected_redirect:
            assert response.headers["Location"].startswith(url_for(expected_redirect))


def test_audit_certificate_add(app, admin_client):
    now = datetime.now()
    with app.test_request_context():
        url = url_for("auditor_certificate.auditor_certificate_add")
        response = admin_client.get(url)
        assert response.status_code == 200

        certificate_payload = {
            "ro_code": "140000",  # Must match your filter_by query exactly
            "ro_name": "Regional Office - North",
            "purpose": "Annual Statutory Audit for FY 2025-26",
            "date_of_request": "2026-02-01",  # String format for Form parsing
            "bid_closing_date": "2026-03-15",
            "certificate_issued_date": "2026-02-10",
            "invoice_received_date": "2026-02-12",
            "invoice_date": "2026-02-11",
            "remarks": f"Priority request.{now}",
            "request_id": "REQ-AUD-9921",
            "utr_number": "",
        }
        response = admin_client.post(
            url, data=certificate_payload, follow_redirects=True
        )

        assert f"Priority request.{now}" in response.get_data(as_text=True)
        assert response.request.path != url_for(
            "auditor_certificate.auditor_certificate_add"
        )


def test_audit_certificate_edit(app, admin_client, auditor_certificate_factory):
    with app.test_request_context():
        # 1. SETUP: Find an existing record or create one

        now = datetime.now()

        target_obj = auditor_certificate_factory(remarks=f"Added a remark: {now}")

        # db.session.add(target_obj)
        # db.session.commit()
        assert target_obj.remarks == f"Added a remark: {now}"
        # 2. GET THE EDIT URL
        edit_url = url_for(
            "auditor_certificate.auditor_certificate_edit", id=target_obj.id
        )

        # 3. PREPARE MODIFIED DATA
        # Tip: Include all required fields, not just the one you are changing

        edit_payload = {
            "ro_code": "140000",
            "ro_name": "Updated Regional Office Name",  # This is the change
            "purpose": "Annual Statutory Audit for FY 2025-26",
            "date_of_request": "2026-02-01",
            "remarks": f"Added a remark during edit.{now}",
        }

        # 4. PERFORM THE POST
        response = admin_client.post(edit_url, data=edit_payload, follow_redirects=True)

        # 5. VERIFY SUCCESS
        assert response.status_code == 200

        # 6. ASSERT MODIFICATION
        # Critical: Refresh the object from the DB
        db.session.refresh(target_obj)

        assert target_obj.ro_name == "Updated Regional Office Name"
        assert target_obj.remarks == f"Added a remark during edit.{now}"
        assert response.request.path != url_for(
            "auditor_certificate.auditor_certificate_edit", id=target_obj.id
        )

        response = admin_client.get(edit_url)
        assert response.status_code == 200


def test_audit_certificate_view(app, admin_client, auditor_certificate_factory):
    with app.test_request_context():
        now = datetime.now()
        target_obj = auditor_certificate_factory(remarks=f"Added a remark: {now}")

        # db.session.add(target_obj)
        #   db.session.commit()
        assert target_obj.remarks == f"Added a remark: {now}"
        view_url = url_for(
            "auditor_certificate.auditor_certificate_view", id=target_obj.id
        )
        response = admin_client.get(view_url)

        assert response.status_code == 200

        response_text = response.get_data(as_text=True)
        assert f"Added a remark: {now}" in response_text
