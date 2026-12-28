import io

import pandas as pd
import pytest
from flask import url_for
from werkzeug.datastructures import FileStorage

from app.brs.models import BRS, BRSMonth, DeleteEntries, db

# from app.models import BRS, BRSMonth
BRS_PERMISSION_MATRIX = [
    (
        "brs.enter_brs",
        {"brs_id": 1, "requirement": "cash"},
        {
            "admin_client": (200, None),
            "ro_client": (200, None),
            "oo_client": (200, None),
            "diff_ro_client": (404, None),
            "diff_oo_client": (404, None),
            "coinsurance_hub_user_client": (404, None),
            "ho_motor_tp_user_client": (404, None),
            "ro_motor_tp_user_client": (404, None),
            "client": (302, "users.login_page"),
        },
    ),
    (
        "brs.brs_auto_upload_prev_month",
        {},
        {
            "admin_client": (200, None),
            "ro_client": (200, None),
            "oo_client": (200, None),
            "diff_ro_client": (200, None),
            "diff_oo_client": (200, None),
            "coinsurance_hub_user_client": (200, None),
            "ho_motor_tp_user_client": (200, None),
            "ro_motor_tp_user_client": (200, None),
            "client": (200, None),
        },
    ),
    (
        "brs.brs_home_page",
        {},
        {
            "admin_client": (302, "brs.brs_dashboard"),
            "ro_client": (302, "brs.brs_dashboard"),
            "oo_client": (200, None),
            "diff_ro_client": (302, "brs.brs_dashboard"),
            "diff_oo_client": (200, None),
            "coinsurance_hub_user_client": (404, None),
            "ho_motor_tp_user_client": (404, None),
            "ro_motor_tp_user_client": (404, None),
            "client": (302, "users.login_page"),
        },
    ),
    (
        "brs.brs_ro_wise",
        {"ro_code": "140000", "month": "December-2025"},
        {
            "admin_client": (200, None),
            "ro_client": (200, None),
            "oo_client": (302, "main.index"),
            "diff_ro_client": (404, None),
            "diff_oo_client": (302, "main.index"),
            "coinsurance_hub_user_client": (302, "main.index"),
            "ho_motor_tp_user_client": (302, "main.index"),
            "ro_motor_tp_user_client": (302, "main.index"),
            "client": (302, "users.login_page"),
        },
    ),
    (
        "brs.brs_percentage",
        {},
        {
            "admin_client": (200, None),
            "ro_client": (302, "main.index"),
            "oo_client": (302, "main.index"),
            "diff_ro_client": (302, "main.index"),
            "diff_oo_client": (302, "main.index"),
            "coinsurance_hub_user_client": (302, "main.index"),
            "ho_motor_tp_user_client": (302, "main.index"),
            "ro_motor_tp_user_client": (302, "main.index"),
            "client": (302, "users.login_page"),
        },
    ),
    (
        "brs.brs_dashboard",
        {},
        {
            "admin_client": (200, None),
            "ro_client": (200, None),
            "oo_client": (302, "main.index"),
            "diff_ro_client": (200, None),
            "diff_oo_client": (302, "main.index"),
            "coinsurance_hub_user_client": (302, "main.index"),
            "ho_motor_tp_user_client": (302, "main.index"),
            "ro_motor_tp_user_client": (302, "main.index"),
            "client": (302, "users.login_page"),
        },
    ),
    (
        "brs.enable_month_deletion",
        {},
        {
            "admin_client": (200, None),
            "ro_client": (302, "main.index"),
            "oo_client": (302, "main.index"),
            "diff_ro_client": (302, "main.index"),
            "diff_oo_client": (302, "main.index"),
            "coinsurance_hub_user_client": (302, "main.index"),
            "ho_motor_tp_user_client": (302, "main.index"),
            "ro_motor_tp_user_client": (302, "main.index"),
            "client": (302, "users.login_page"),
        },
    ),
    (
        "brs.list_month_deletions",
        {},
        {
            "admin_client": (200, None),
            "ro_client": (302, "main.index"),
            "oo_client": (302, "main.index"),
            "diff_ro_client": (302, "main.index"),
            "diff_oo_client": (302, "main.index"),
            "coinsurance_hub_user_client": (302, "main.index"),
            "ho_motor_tp_user_client": (302, "main.index"),
            "ro_motor_tp_user_client": (302, "main.index"),
            "client": (302, "users.login_page"),
        },
    ),
    (
        "brs.upload_brs",
        {"brs_key": "1"},
        {
            "admin_client": (200, None),
            "ro_client": (200, None),
            "oo_client": (200, None),
            "diff_ro_client": (404, None),
            "diff_oo_client": (404, None),
            "coinsurance_hub_user_client": (404, None),
            "ho_motor_tp_user_client": (404, None),
            "ro_motor_tp_user_client": (404, None),
            "client": (302, "users.login_page"),
        },
    ),
    (
        "brs.view_consolidated_brs",
        {"brs_key": "1", "display": "pdf"},
        {
            "admin_client": (200, None),
            "ro_client": (200, None),
            "oo_client": (200, None),
            "diff_ro_client": (404, None),
            "diff_oo_client": (404, None),
            "coinsurance_hub_user_client": (404, None),
            "ho_motor_tp_user_client": (404, None),
            "ro_motor_tp_user_client": (404, None),
            "client": (302, "users.login_page"),
        },
    ),
    (
        "brs.download_format",
        {"requirement": "cash"},
        {
            "admin_client": (200, None),
            "ro_client": (200, None),
            "oo_client": (200, None),
            "diff_ro_client": (200, None),
            "diff_oo_client": (200, None),
            "coinsurance_hub_user_client": (200, None),
            "ho_motor_tp_user_client": (200, None),
            "ro_motor_tp_user_client": (200, None),
            "client": (302, "users.login_page"),
        },
    ),
    (
        "brs.view_brs",
        {"brs_key": "1"},
        {
            "admin_client": (200, None),
            "ro_client": (200, None),
            "oo_client": (200, None),
            "diff_ro_client": (404, None),
            "diff_oo_client": (404, None),
            "coinsurance_hub_user_client": (404, None),
            "ho_motor_tp_user_client": (404, None),
            "ro_motor_tp_user_client": (404, None),
            "client": (302, "users.login_page"),
        },
    ),
    (
        "brs.list_brs_entries",
        {},
        {
            "admin_client": (200, None),
            "ro_client": (200, None),
            "oo_client": (302, "main.index"),
            "diff_ro_client": (200, None),
            "diff_oo_client": (302, "main.index"),
            "coinsurance_hub_user_client": (302, "main.index"),
            "ho_motor_tp_user_client": (302, "main.index"),
            "ro_motor_tp_user_client": (302, "main.index"),
            "client": (302, "users.login_page"),
        },
    ),
    (
        "brs.list_brs_entries_exceptions",
        {},
        {
            "admin_client": (200, None),
            "ro_client": (302, "main.index"),
            "oo_client": (302, "main.index"),
            "diff_ro_client": (302, "main.index"),
            "diff_oo_client": (302, "main.index"),
            "coinsurance_hub_user_client": (302, "main.index"),
            "ho_motor_tp_user_client": (302, "main.index"),
            "ro_motor_tp_user_client": (302, "main.index"),
            "client": (302, "users.login_page"),
        },
    ),
    (
        "brs.list_brs_items",
        {"entry_type": "outstanding"},
        {
            "admin_client": (200, None),
            "ro_client": (200, None),
            "oo_client": (302, "main.index"),
            "diff_ro_client": (200, None),
            "diff_oo_client": (302, "main.index"),
            "coinsurance_hub_user_client": (302, "main.index"),
            "ho_motor_tp_user_client": (302, "main.index"),
            "ro_motor_tp_user_client": (302, "main.index"),
            "client": (302, "users.login_page"),
        },
    ),
    # (
    #     "brs.get_schedule_bbc_updated",
    #     {"office_code": "140300", "month": "December-2025"},
    #     {
    #         "admin_client": (200, None),
    #         "ro_client": (200, None),
    #         "oo_client": (200, None),
    #         "coinsurance_hub_user_client": (200, None),
    #         "ho_motor_tp_user_client": (200, None),
    #         "ro_motor_tp_user_client": (200, None),
    #         "client": (200, None),
    #     },
    # ),
    (
        "brs.get_schedule_bbc_updated_v2",
        {"office_code": "140300", "month": "December-2025"},
        {
            "admin_client": (200, None),
            "ro_client": (200, None),
            "oo_client": (200, None),
            "diff_ro_client": (200, None),
            "diff_oo_client": (200, None),
            "coinsurance_hub_user_client": (200, None),
            "ho_motor_tp_user_client": (200, None),
            "ro_motor_tp_user_client": (200, None),
            "client": (200, None),
        },
    ),
    (
        "brs.get_percent_completion",
        {"regional_office_code": "140000"},
        {
            "admin_client": (200, None),
            "ro_client": (200, None),
            "oo_client": (200, None),
            "diff_ro_client": (200, None),
            "diff_oo_client": (200, None),
            "coinsurance_hub_user_client": (200, None),
            "ho_motor_tp_user_client": (200, None),
            "ro_motor_tp_user_client": (200, None),
            "client": (200, None),
        },
    ),
    (
        "brs.get_percent_completion_list",
        {},
        {
            "admin_client": (200, None),
            "ro_client": (302, "main.index"),
            "oo_client": (302, "main.index"),
            "diff_ro_client": (302, "main.index"),
            "diff_oo_client": (302, "main.index"),
            "coinsurance_hub_user_client": (302, "main.index"),
            "ho_motor_tp_user_client": (302, "main.index"),
            "ro_motor_tp_user_client": (302, "main.index"),
            "client": (302, "users.login_page"),
        },
    ),
    (
        "brs.add_bank_account",
        {},
        {
            "admin_client": (200, None),
            "ro_client": (302, "main.index"),
            "oo_client": (302, "main.index"),
            "diff_ro_client": (302, "main.index"),
            "diff_oo_client": (302, "main.index"),
            "coinsurance_hub_user_client": (302, "main.index"),
            "ho_motor_tp_user_client": (302, "main.index"),
            "ro_motor_tp_user_client": (302, "main.index"),
            "client": (302, "users.login_page"),
        },
    ),
]

USER_FIXTURES = [
    "client",
    "admin_client",
    "ro_client",
    "oo_client",
    "diff_ro_client",
    "diff_oo_client",
    "coinsurance_hub_user_client",
    "ho_motor_tp_user_client",
    "ro_motor_tp_user_client",
]

DELETE_MATRIX = [
    (
        "brs.edit_month_deletion",
        {"month_id": "1"},
        {
            "admin_client": (200, None),
            "ro_client": (302, "main.index"),
            "oo_client": (302, "main.index"),
            "diff_ro_client": (302, "main.index"),
            "diff_oo_client": (302, "main.index"),
            "coinsurance_hub_user_client": (302, "main.index"),
            "ho_motor_tp_user_client": (302, "main.index"),
            "ro_motor_tp_user_client": (302, "main.index"),
            "client": (302, "users.login_page"),
        },
    ),
]


@pytest.fixture
def brs_factory():
    def create(**kwargs):
        obj = BRS(
            uiic_regional_code="140000",
            uiic_office_code="140300",
            financial_year="24-25",
            month="December-2026",
            cash_bank="AXIS BANK",
            **kwargs,
        )

        db.session.add(obj)
        db.session.commit()

        return obj

    return create


@pytest.fixture
def brs_month_factory(brs_factory):
    def create(**kwargs):
        brs = brs_factory()

        obj = BRSMonth(
            brs_id=brs.id,
            brs=brs,
            brs_type="Cash",
            prepared_by="test",
            prepared_by_employee_number="44515",
            **kwargs,
        )

        db.session.add(obj)
        db.session.commit()

        return obj

    return create


@pytest.fixture
def brs_test_dfs_cash():
    valid_df = pd.DataFrame(
        {
            "instrument_no": ["1001", "1002"],
            "instrument_amount": [100, 200],
            "date_of_collection": ["01/02/2025", "02/02/2025"],
        }
    )
    future_date_df = pd.DataFrame(
        {
            "instrument_no": ["1001", "1002"],
            "instrument_amount": [100, 200],
            "date_of_collection": ["01/02/2025", "02/02/2035"],
        }
    )

    amount_mismatch_df = pd.DataFrame(
        {
            "instrument_no": ["1001", "1002"],
            "instrument_amount": [100, 201],
            "date_of_collection": ["01/02/2025", "02/02/2025"],
        }
    )

    negative_amount_df = pd.DataFrame(
        {
            "instrument_no": ["1001"],
            "instrument_amount": [-500],
            "instrument_date": ["2026-02-01"],
        }
    )

    missing_column_df = pd.DataFrame(
        {
            "instrument_no": ["1001"],
            "instrument_date": ["2026-02-01"],
        }
    )

    empty_df = pd.DataFrame({})
    only_instrument_amount_df = pd.DataFrame({"instrument_amount": [100]})
    only_date_of_coll_df = pd.DataFrame({"date_of_collection": ["01/02/2025"]})
    missing_date_of_coll_df = pd.DataFrame(
        {"instrument_amount": [100], "date_of_collection": [None]}
    )

    invalid_date_of_coll_df = pd.DataFrame(
        {"instrument_amount": [100], "date_of_collection": ["asdfasdf"]}
    )

    # invalid_instrument_amount_df = pd.DataFrame(
    #     {"instrument_amount": ["100"], "date_of_collection": ["01/02/2025"]}
    # )

    missing_value_in_one_col_df = pd.DataFrame(
        {
            # "instrument_no": ["1001", None],
            "instrument_amount": [100, None],
            "date_of_collection": ["01/02/2025", "01/02/2025"],
        }
    )
    return {
        "valid": valid_df,
        "negative_amount": negative_amount_df,
        "missing_column": missing_column_df,
        "empty_df": empty_df,
        "only_instrument_amount_df": only_instrument_amount_df,
        "invalid_date_of_coll_df": invalid_date_of_coll_df,
        "missing_value_in_one_col_df": missing_value_in_one_col_df,
        "missing_date_of_coll_df": missing_date_of_coll_df,
        "amount_mismatch_df": amount_mismatch_df,
        "only_date_of_coll_df": only_date_of_coll_df,
        "future_date_df": future_date_df,
        # "invalid_instrument_amount_df": invalid_instrument_amount_df,
    }


@pytest.mark.parametrize(
    "endpoint, kwargs, role_matrix",
    BRS_PERMISSION_MATRIX,
)
@pytest.mark.parametrize(
    "client_fixture",
    USER_FIXTURES,
)
def test_brs_matrix(
    app,
    request,
    endpoint,
    kwargs,
    role_matrix,
    client_fixture,
    brs_factory,
    brs_month_factory,
):
    client = request.getfixturevalue(client_fixture)

    with app.test_request_context():
        call_kwargs = kwargs.copy()

        if "brs_id" in call_kwargs or "brs_key" in call_kwargs:
            if "brs_id" in call_kwargs:
                obj = brs_factory()
                call_kwargs["brs_id"] = obj.id
            if "brs_key" in call_kwargs:
                obj = brs_month_factory()
                call_kwargs["brs_key"] = obj.id

        response = client.get(
            url_for(endpoint, **call_kwargs),
            follow_redirects=False,
        )

        assert response.status_code == role_matrix[client_fixture][0]

        expected_redirect = role_matrix[client_fixture][1]
        if expected_redirect:
            location = response.headers.get("Location")
            assert location.startswith(url_for(expected_redirect))


@pytest.fixture
def brs_delete_month_factory():
    def create(**kwargs):
        obj = DeleteEntries(
            txt_month="December-2026",
            bool_enable_delete=True,
            created_by="test",
            **kwargs,
        )
        db.session.add(obj)
        db.session.commit()
        return obj

    return create


@pytest.mark.parametrize(
    "endpoint, kwargs, role_matrix",
    DELETE_MATRIX,
)
@pytest.mark.parametrize(
    "client_fixture",
    USER_FIXTURES,
)
def test_brs_delete_entries_matrix(
    app,
    request,
    endpoint,
    kwargs,
    role_matrix,
    client_fixture,
    brs_delete_month_factory,
):
    client = request.getfixturevalue(client_fixture)

    with app.test_request_context():
        call_kwargs = kwargs.copy()

        obj = brs_delete_month_factory()
        call_kwargs["month_id"] = obj.id

        response = client.get(
            url_for(endpoint, **call_kwargs),
            follow_redirects=False,
        )

        assert response.status_code == role_matrix[client_fixture][0]

        expected_redirect = role_matrix[client_fixture][1]
        if expected_redirect:
            location = response.headers.get("Location")
            assert location.startswith(url_for(expected_redirect))


@pytest.mark.parametrize(
    "client_fixture, expected_status",
    [
        ("admin_client", 200),
        ("ro_client", 404),
        (
            "oo_client",
            404,
        ),
        ("coinsurance_hub_user_client", 404),
        ("ho_motor_tp_user_client", 404),
        ("ro_motor_tp_user_client", 404),
        (
            "client",
            302,
        ),
    ],
)
def test_enter_brs_access_test(app, request, client_fixture, expected_status):
    client = request.getfixturevalue(client_fixture)
    with app.app_context():
        brs = BRS(
            uiic_regional_code="130000",
            uiic_office_code="130400",
            financial_year="24-25",
            month="December-2026",
            cash_bank="AXIS BANK",
        )

        db.session.add(brs)
        db.session.commit()

        # # brs = brs_factory()
        # with app.test_request_context():
        url = url_for(
            "brs.enter_brs",
            brs_id=brs.id,
            requirement="cash",
        )

        response = client.get(url)

        assert response.status_code == expected_status


def test_enter_brs_post_success(
    app,
    oo_client,
    brs_factory,
    monkeypatch,
):
    with app.app_context():
        brs = brs_factory()
        url = url_for(
            "brs.enter_brs",
            brs_id=brs.id,
            requirement="cash",
        )

    # Disable duplicate check
    monkeypatch.setattr(
        "app.brs.routes.prevent_duplicate_brs",
        lambda requirement, brs_id: False,
    )

    # Mock previous month calculation
    monkeypatch.setattr(
        "app.brs.routes.get_prev_month_amount",
        lambda requirement, brs_id: (1000, 500),
    )

    # Disable upload logic (since we're not testing it here)
    monkeypatch.setattr(
        "app.brs.routes.upload_df_entries",
        lambda *args, **kwargs: None,
    )

    # with app.test_request_context():

    payload = {
        "date_of_month": "01/02/2025",
        "brs_type": "cash",
        "int_opening_balance": 1000,
        "int_opening_on_hand": 500,
        "int_fund_transfer": 1500,
        "int_closing_balance": 0,  # prevents upload block
        "prepared_by": "test",
        "prepared_by_employee_number": "44515",
    }

    response = oo_client.post(
        url,
        data=payload,
        follow_redirects=False,
    )

    # Should redirect after success
    assert response.status_code == 302

    # Verify DB row created
    with app.test_request_context():
        # assert BRSMonth.query.count() == 1
        brs_query = db.session.scalar(
            db.select(BRSMonth).where(BRSMonth.brs_id == brs.id)
        )
        assert brs_query.int_opening_balance == 1000
        assert brs_query.int_opening_on_hand == 500
        assert brs_query.int_fund_transfer == 1500
        assert brs_query.int_closing_balance == 0
        assert brs_query.prepared_by == "test"
        assert brs_query.prepared_by_employee_number == "44515"
    #   assert b"add_brs_entry" in response.data or response.status_code == 200


@pytest.mark.parametrize(
    "df_key, expected_status, expected_text",
    [
        ("valid", 302, None),
        ("negative_amount", 200, "contains negative values"),
        ("missing_column", 200, "Missing required column"),
        ("empty_df", 200, "Error processing file"),
        ("only_instrument_amount_df", 200, "Missing required date column"),
        ("invalid_date_of_coll_df", 200, "Invalid dates found in"),
        (
            "missing_value_in_one_col_df",
            200,
            "Some required fields have empty cells. Please fill all fields.",
        ),
        ("amount_mismatch_df", 200, "does not match with "),
        ("missing_date_of_coll_df", 200, "Invalid dates found in"),
        ("only_date_of_coll_df", 200, "Missing required column"),
        #   ("invalid_instrument_amount_df", 200, "must be a valid numeric value"),
        ("future_date_df", 200, "cannot be in the future"),
    ],
)
def test_enter_brs_post_with_upload_df_cash(
    app,
    oo_client,
    brs_factory,
    monkeypatch,
    brs_test_dfs_cash,
    df_key,
    expected_status,
    expected_text,
):
    with app.app_context():
        brs = brs_factory()
        url = url_for(
            "brs.enter_brs",
            brs_id=brs.id,
            requirement="cash",
        )

    # Disable duplicate check
    monkeypatch.setattr(
        "app.brs.routes.prevent_duplicate_brs",
        lambda requirement, brs_id: False,
    )

    # Mock previous month calculation
    monkeypatch.setattr(
        "app.brs.routes.get_prev_month_amount",
        lambda requirement, brs_id: (1000, 500),
    )

    # Track upload call
    # upload_called = {"called": False, "args": None}

    # def fake_upload(file, requirement, table_name, brs_month_id):
    #     upload_called["called"] = True
    #     upload_called["args"] = (requirement, table_name)

    # monkeypatch.setattr(
    #     "app.brs.routes.upload_df_entries",
    #     fake_upload,
    # )

    # ---------------------------
    # Create valid CSV for CASH
    # ---------------------------
    df = brs_test_dfs_cash[df_key]

    csv_buffer = io.BytesIO()
    df.to_csv(csv_buffer, index=False)
    csv_buffer.seek(0)

    file_storage = FileStorage(
        stream=csv_buffer,
        filename="test.csv",
        content_type="text/csv",
    )

    # with app.test_request_context():

    payload = {
        "date_of_month": "01/02/2025",
        "brs_type": "cash",
        "int_opening_balance": 1000,
        "int_opening_on_hand": 500,
        "int_transactions": 300,
        "int_fund_transfer": 1500,
        "int_closing_balance": 300,  # MUST be > 0 to trigger upload
        "int_deposited_not_credited": 300,
        "prepared_by": "test",
        "prepared_by_employee_number": "44515",
        "file_outstanding_entries": file_storage,
    }

    response = oo_client.post(
        url,
        data=payload,
        content_type="multipart/form-data",
        follow_redirects=False,
    )
    # print(response.get_data(as_text=True))
    # content = response.get_data(as_text=True)
    # assert "contains negative values" in content
    assert response.status_code == expected_status

    if expected_status == 302:
        with app.test_request_context():
            # assert BRSMonth.query.count() == 1
            brs_query = db.session.scalar(
                db.select(BRSMonth).where(BRSMonth.brs_id == brs.id)
            )
            assert brs_query.int_opening_balance == 1000
            assert brs_query.int_opening_on_hand == 500
            assert brs_query.int_transactions == 300
            assert brs_query.int_deposited_not_credited == 300

            assert brs_query.int_fund_transfer == 1500
            assert brs_query.int_closing_balance == 300
            assert brs_query.prepared_by == "test"
            assert brs_query.prepared_by_employee_number == "44515"

    if expected_text:
        assert expected_text in response.get_data(as_text=True)
    # # Verify DB object created
    # with app.app_context():
    #     brs_month = db.session.scalar(
    #         db.select(BRSMonth).where(BRSMonth.brs_id == brs.id)
    #     )

    #     assert brs_month is not None
    #     assert float(brs_month.int_closing_balance) == 300

    # # Verify upload triggered
    # assert upload_called["called"] is True
    # assert upload_called["args"][0] == "cash"
