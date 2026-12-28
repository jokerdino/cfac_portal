from datetime import date
from io import BytesIO

import pytest
from flask import url_for
from sqlalchemy import select

from app.pg_tieup.pg_tieup_model import PaymentGatewayTieup
from app.pg_tieup.pg_tieup_routes import upload_document
from extensions import db


@pytest.fixture
def pg_tieup_valid_data():
    return {
        "name_of_head_office_department": "Finance Department",
        "date_of_request_from_head_office_department": "2026-12-01",
        "name_of_tieup_partner": "Test Payment Partner",
        "similar_request_from_other_department": "y",
        "nodal_office_agree_for_pg_vender": "y",
        "mou_validity_date": "2027-12-31",
        "ro_code": "140000",
        "nodal_office_code": "140300",
        "nodal_office_name": "Chennai RO",
        "tieup_partner_id_for_bank_mandate": "TEST123456",
        "date_informed_to_bank_for_bank_mandate": "2026-12-02",
        "date_of_receipt_of_bank_mandate_with_bank_seal": "2026-12-03",
        "date_bank_mandate_shared_with_pg_vendor": "2026-12-04",
        "payment_gateway_type": "Tie-up (Own)",
        "mid_or_similar_id_as_per_pg_vendor": "",
        "old_mid_name": "",
        "date_of_receipt_of_staging_details": "",
        "date_of_sharing_staging_details_to_head_office_dept": "",
        "staging_details": "",
        "date_of_receipt_of_production_details": "",
        "production_details": "",
        "bank_account_details_where_credit_is_expected": "Test Account",
        "bank_name": "Test Bank",
        "bank_account_number": "123456789012",
        "whether_t_plus_one_transfer_happening": "y",
        "brs_done_upto": "",
        "spoc_name": "Test SPOC",
        "spoc_employee_number": "123456",
        "ro_spoc_email_address": "ro@example.com",
        "nodal_office_spoc_email_address": "nodal@example.com",
        "nodal_office_gst_address": "Chennai, Tamil Nadu",
        "date_of_bank_charges_jv_passed_to_nodal_office": "",
        "gl_code": "123456",
        "bank_code": "001",
        "bank_branch_code": "000123",
    }


@pytest.fixture
def pg_tieup_factory(db_session):
    def create(**kwargs):
        obj = PaymentGatewayTieup(
            name_of_head_office_department="Finance Department",
            date_of_request_from_head_office_department=date(2026, 12, 1),
            name_of_tieup_partner="Test Payment Partner",
            ro_code="140000",
            nodal_office_code="140300",
            nodal_office_name="Chennai RO",
            tieup_partner_id_for_bank_mandate="TEST123456",
            payment_gateway_type="Tie-up (Own)",
            spoc_name="Test SPOC",
            spoc_employee_number="123456",
            ro_spoc_email_address="ro@example.com",
            nodal_office_spoc_email_address="nodal@example.com",
            nodal_office_gst_address="Chennai, Tamil Nadu",
            **kwargs,
            created_by="asdf",
        )

        db.session.add(obj)
        db.session.commit()
        return obj

    return create


@pytest.fixture
def upload_root(app, tmp_path):
    app.config["UPLOAD_FOLDER_PATH"] = tmp_path
    return tmp_path


def test_add_pg_tieup(
    app,
    admin_client,
    db_session,
    monkeypatch,
    pg_tieup_valid_data,
):
    uploaded = {}

    def mock_upload_document(
        obj,
        form,
        file_string,
        file_field,
        storage_field,
        document_type,
    ):
        uploaded["obj"] = obj
        uploaded["file_field"] = file_field
        uploaded["storage_field"] = storage_field
        uploaded["document_type"] = document_type

    monkeypatch.setattr(
        "app.pg_tieup.pg_tieup_routes.upload_document",
        mock_upload_document,
    )

    data = pg_tieup_valid_data.copy()

    data["bank_mandate_file_string"] = (
        BytesIO(b"Test bank mandate"),
        "bank_mandate.pdf",
        "application/pdf",
    )

    response = admin_client.post(
        url_for("pg_tieup.add_pg_tieup"),
        data=data,
        follow_redirects=False,
    )

    assert response.status_code == 302

    pg_tieup = db_session.scalar(
        select(PaymentGatewayTieup).order_by(PaymentGatewayTieup.id.desc())
    )

    assert pg_tieup is not None
    assert pg_tieup.name_of_tieup_partner == "Test Payment Partner"
    assert pg_tieup.payment_gateway_type == "Tie-up (Own)"

    assert response.headers["Location"] == url_for(
        "pg_tieup.view_pg_tieup",
        key=pg_tieup.id,
    )

    assert uploaded["obj"] is pg_tieup
    assert uploaded["file_field"] == "bank_mandate_file"
    assert uploaded["storage_field"] == "bank_mandate"
    assert uploaded["document_type"] == "bank_mandate"


def test_add_pg_tieup_billdesk_requires_mid(
    admin_client,
    pg_tieup_valid_data,
):
    data = pg_tieup_valid_data.copy()
    data["payment_gateway_type"] = "Billdesk (UIIC)"
    data["mid_or_similar_id_as_per_pg_vendor"] = ""

    response = admin_client.post(
        url_for("pg_tieup.add_pg_tieup"),
        data=data,
    )

    assert response.status_code == 200
    assert b"MID data is required" in response.data


def test_add_pg_tieup_billdesk_with_mid(
    admin_client,
    pg_tieup_valid_data,
    monkeypatch,
):
    monkeypatch.setattr(
        "app.pg_tieup.pg_tieup_routes.upload_document",
        lambda *args, **kwargs: None,
    )

    data = pg_tieup_valid_data.copy()
    data["payment_gateway_type"] = "Billdesk (UIIC)"
    data["mid_or_similar_id_as_per_pg_vendor"] = "MID123456"

    response = admin_client.post(
        url_for("pg_tieup.add_pg_tieup"),
        data=data,
        follow_redirects=False,
    )

    assert response.status_code == 302


@pytest.mark.parametrize(
    "client_fixture, expected_status",
    [
        ("admin_client", 200),
        ("ro_client", 302),
        ("oo_client", 302),
        ("coinsurance_hub_user_client", 302),
        ("client", 302),
    ],
)
def test_add_pg_tieup_permissions(
    app,
    request,
    client_fixture,
    expected_status,
):
    client = request.getfixturevalue(client_fixture)

    response = client.get(
        url_for("pg_tieup.add_pg_tieup"),
        follow_redirects=False,
    )

    assert response.status_code == expected_status


def test_edit_pg_tieup_get(
    admin_client,
    pg_tieup_factory,
):
    obj = pg_tieup_factory()

    response = admin_client.get(
        url_for("pg_tieup.edit_pg_tieup", key=obj.id),
    )

    assert response.status_code == 200
    assert b"Test Payment Partner" in response.data


def test_edit_pg_tieup_post(
    admin_client,
    db_session,
    pg_tieup_factory,
    pg_tieup_valid_data,
    monkeypatch,
):
    obj = pg_tieup_factory()

    uploaded = {}

    def mock_upload_document(
        obj,
        form,
        file_string,
        file_field,
        storage_field,
        document_type,
    ):
        uploaded["obj"] = obj
        uploaded["file_field"] = file_field
        uploaded["storage_field"] = storage_field
        uploaded["document_type"] = document_type

    monkeypatch.setattr(
        "app.pg_tieup.pg_tieup_routes.upload_document",
        mock_upload_document,
    )

    data = pg_tieup_valid_data.copy()
    data["name_of_tieup_partner"] = "Updated Payment Partner"

    response = admin_client.post(
        url_for("pg_tieup.edit_pg_tieup", key=obj.id),
        data=data,
        follow_redirects=False,
    )

    assert response.status_code == 302

    db_session.refresh(obj)

    assert obj.name_of_tieup_partner == "Updated Payment Partner"

    assert response.headers["Location"] == url_for(
        "pg_tieup.view_pg_tieup",
        key=obj.id,
    )

    assert uploaded["obj"] is obj
    assert uploaded["file_field"] == "bank_mandate_file"
    assert uploaded["storage_field"] == "bank_mandate"
    assert uploaded["document_type"] == "bank_mandate"


def test_edit_pg_tieup_billdesk_requires_mid(
    admin_client,
    pg_tieup_factory,
    pg_tieup_valid_data,
):
    obj = pg_tieup_factory()

    data = pg_tieup_valid_data.copy()
    data["payment_gateway_type"] = "Billdesk (UIIC)"
    data["mid_or_similar_id_as_per_pg_vendor"] = ""

    response = admin_client.post(
        url_for("pg_tieup.edit_pg_tieup", key=obj.id),
        data=data,
    )

    assert response.status_code == 200
    assert b"MID data is required" in response.data

    # Ensure existing record was not modified.
    assert obj.payment_gateway_type == "Tie-up (Own)"


def test_edit_pg_tieup_not_found(admin_client):
    response = admin_client.get(
        url_for("pg_tieup.edit_pg_tieup", key=999999),
    )

    assert response.status_code == 404


@pytest.mark.parametrize(
    "client_fixture, expected_status",
    [
        ("admin_client", 200),
        ("ro_client", 302),
        ("oo_client", 302),
        ("coinsurance_hub_user_client", 302),
        ("ho_motor_tp_user_client", 302),
        ("ro_motor_tp_user_client", 302),
        ("client", 302),
    ],
)
def test_edit_pg_tieup_permissions(
    app,
    request,
    client_fixture,
    expected_status,
    pg_tieup_factory,
):
    client = request.getfixturevalue(client_fixture)
    obj = pg_tieup_factory()

    response = client.get(
        url_for("pg_tieup.edit_pg_tieup", key=obj.id),
        follow_redirects=False,
    )

    assert response.status_code == expected_status


from types import SimpleNamespace

from werkzeug.datastructures import FileStorage


def test_upload_document_success(app, upload_root):
    model = SimpleNamespace(bank_mandate=None)

    uploaded_file = FileStorage(
        stream=BytesIO(b"Test bank mandate content"),
        filename="bank_mandate.pdf",
        content_type="application/pdf",
    )

    form = SimpleNamespace(data={"bank_mandate_file": uploaded_file})

    with app.app_context():
        upload_document(
            model,
            form,
            "bank_mandate_file",
            "bank_mandate",
            "bank_mandate",
            "bank_mandate",
        )

    folder = upload_root / "pg_tieup" / "bank_mandate"

    assert folder.exists()

    saved_file = folder / model.bank_mandate

    assert saved_file.exists()
    assert saved_file.read_bytes() == b"Test bank mandate content"
    assert model.bank_mandate.startswith("bank_mandate_")
    assert saved_file.suffix == ".pdf"


def test_upload_document_sanitizes_filename(app, upload_root):
    model = SimpleNamespace(bank_mandate=None)

    uploaded_file = FileStorage(
        stream=BytesIO(b"Test content"),
        filename="../../unsafe folder/my document.pdf",
        content_type="application/pdf",
    )

    form = SimpleNamespace(data={"bank_mandate_file": uploaded_file})

    with app.app_context():
        upload_document(
            model,
            form,
            "bank_mandate_file",
            "bank_mandate",
            "bank_mandate",
            "bank_mandate",
        )

    folder = upload_root / "pg_tieup" / "bank_mandate"
    saved_file = folder / model.bank_mandate

    assert saved_file.exists()
    assert "/" not in model.bank_mandate
    assert "\\" not in model.bank_mandate
    assert saved_file.read_bytes() == b"Test content"


def test_upload_document_without_file(app, upload_root):
    model = SimpleNamespace(bank_mandate="existing_mandate.pdf")

    form = SimpleNamespace(data={"bank_mandate_file": None})

    with app.app_context():
        upload_document(
            model,
            form,
            "bank_mandate_file",
            "bank_mandate",
            "bank_mandate",
            "bank_mandate",
        )

    assert model.bank_mandate == "existing_mandate.pdf"

    folder = upload_root / "pg_tieup" / "bank_mandate"
    assert folder.exists()
    assert list(folder.iterdir()) == []


import pytest


@pytest.mark.parametrize(
    "document_type, folder_name, model_attribute, filename",
    [
        ("bank_mandate", "bank_mandate", "bank_mandate", "mandate.pdf"),
        ("agreement", "agreements", "agreement_file", "agreement.pdf"),
        ("confirmation", "confirmation", "confirmation_file", "confirmation.xlsx"),
    ],
)
def test_upload_document_custom_attributes(
    app,
    upload_root,
    document_type,
    folder_name,
    model_attribute,
    filename,
):
    model = SimpleNamespace()
    uploaded_file = FileStorage(
        stream=BytesIO(b"Test document"),
        filename=filename,
    )
    form = SimpleNamespace(data={"document": uploaded_file})

    with app.app_context():
        upload_document(
            model,
            form,
            "document",
            model_attribute,
            document_type,
            folder_name,
        )

    folder = upload_root / "pg_tieup" / folder_name
    saved_file = folder / getattr(model, model_attribute)

    assert saved_file.exists()
    assert saved_file.read_bytes() == b"Test document"
    assert getattr(model, model_attribute).startswith(f"{document_type}_")
