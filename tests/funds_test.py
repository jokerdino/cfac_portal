import datetime
from datetime import date
from types import SimpleNamespace

import pandas as pd
import pytest
from flask import url_for

from app.funds.funds_model import FundBankStatement, FundDailySheet, db
from app.funds.funds_services import BankStatementServiceCBX


@pytest.fixture
def db_session(app):
    """
    Provides a transactional DB session.
    Rolls back after each test.
    """
    with app.app_context():
        connection = db.engine.connect()
        transaction = connection.begin()

        session = db.session

        yield session

        session.rollback()
        transaction.rollback()
        connection.close()


@pytest.fixture
def service(db_session):
    return BankStatementServiceCBX(db_session)


@pytest.fixture
def sample_df():
    return pd.DataFrame(
        {
            "debit": [100, 200],
            "credit": [0, 50],
            "description": ["Test1", "Test2"],
        }
    )


from tests.factories_test import create_user


@pytest.fixture
def fund_manager(db_session):
    # with app.app_context():
    user = create_user(user_type="admin", role=["fund_manager"])
    db_session.add(user)
    db_session.commit()
    return user


@pytest.fixture
def fund_manager_client(client, fund_manager):

    with client.session_transaction() as session:
        session["_user_id"] = str(fund_manager.id)
        session["_fresh"] = True

    return client


def test_normalize_moves_debit_to_credit(service, sample_df, fund_manager):
    df = service.normalize_bank_statement(sample_df, fund_manager)

    assert df["debit"].isnull().all()
    assert df["credit"].sum() == sample_df["debit"].sum() + sample_df["credit"].sum()
    assert "batch_id" in df.columns


def test_verify_closing_balance_success(service, monkeypatch):

    monkeypatch.setattr(
        "app.funds.funds_services.get_previous_day_closing_balance_refactored",
        lambda *args, **kwargs: 1000,
    )
    df = pd.DataFrame(
        {
            "credit": [500],
            "debit": [None],
        }
    )

    assert service.verify_closing_balance(df, 1500) is True


def test_process_creates_bank_statement_and_pool_credit(
    app, fund_manager, fund_manager_client, tmp_path, monkeypatch, service
):

    monkeypatch.setattr(
        "app.funds.funds_services.get_previous_day_closing_balance_refactored",
        lambda *args, **kwargs: 1000,
    )

    file_path = tmp_path / "statement.xlsx"

    def create_hdfc_statement(file_path):
        with pd.ExcelWriter(file_path, engine="openpyxl") as writer:
            summary = pd.DataFrame(
                [
                    ["Account Number", "123456789"],
                    ["Account Name", "Test Account"],
                    ["Statement Date", "01/01/2028"],
                    ["Closing Balance", 1500],
                ]
            )

            summary.to_excel(
                writer,
                index=False,
                header=False,
                startrow=3,
            )

            transactions = pd.DataFrame(
                {
                    "Transaction Date": ["01/01/2028"],
                    "Value Date": ["01/01/2028"],
                    "Transaction Description": ["NEFT TEST RECEIPT"],
                    "Transaction Amount": [500.0],
                    "Running balance": [500.0],
                    "Debit / Credit": ["C"],
                    "Reference No.": ["123"],
                    "Transaction Branch": ["MAIN"],
                }
            )

            transactions.to_excel(
                writer,
                index=False,
                startrow=14,
            )

    create_hdfc_statement(file_path)

    with file_path.open("rb") as file:
        from datetime import timedelta

        previous_sheet = FundDailySheet(
            date_current_date=date.today() - timedelta(days=1),
            float_amount_hdfc_closing_balance=0,
            created_by="Test",
            # plus any other required columns
        )
        db.session.add(previous_sheet)
        db.session.commit()
        response = fund_manager_client.post(
            url_for("funds.upload_bank_statement"),
            data={"file_upload": (file, "statement.xlsx")},
            content_type="multipart/form-data",
            follow_redirects=True,
        )

        assert response.status_code == 200

    today = date.today()
    bank_statement = db.select(FundBankStatement).where(
        db.func.date(FundBankStatement.date_created_date) == today
    )
    daily_sheets = db.session.scalars(
        db.select(FundDailySheet).where(FundDailySheet.date_current_date == today)
    ).all()

    # assert daily_sheet is not None

    assert len(daily_sheets) == 1
    daily_sheet = daily_sheets[0]
    assert daily_sheet.float_amount_hdfc_closing_balance == 1500
    assert len(db.session.execute(bank_statement).scalars().all()) == 1


def test_enter_outflow_get(
    app,
    fund_manager_client,
    monkeypatch,
):
    param_date = datetime.date(2026, 1, 1)
    date_string = param_date.strftime("%d%m%Y")

    # Mock get_outflow_data
    monkeypatch.setattr(
        "app.funds.funds_routes.get_outflow_data",
        lambda x: (None, [], []),
    )
    prev_daily_sheet = SimpleNamespace(
        float_amount_hdfc_closing_balance=0,
    )
    monkeypatch.setattr(
        "app.funds.funds_routes.fetch_prev_daily_sheet",
        lambda x: prev_daily_sheet,
    )

    # monkeypatch.setattr(
    #     "app.funds.funds_routes.fetch_prev_daily_sheet",
    #     lambda x: prev_daily_sheet,
    # )

    monkeypatch.setattr(
        "app.funds.funds_routes.handle_outflow_form_submission",
        lambda form, date, sheet: None,
    )
    with app.test_request_context():
        url = url_for("funds.enter_outflow", date_string=date_string)
    response = fund_manager_client.get(url)

    assert response.status_code == 200
    assert b"Enter outflow" in response.data  # optional template check


def test_enter_outflow_post_redirects(
    app,
    fund_manager_client,
    monkeypatch,
):
    param_date = datetime.date(2026, 1, 1)
    date_string = param_date.strftime("%d%m%Y")

    monkeypatch.setattr(
        "app.funds.funds_routes.get_outflow_data",
        lambda x: (None, [], []),
    )

    # class DummyForm:
    #     def __init__(self):
    #         self._fields = {}

    #     def validate_on_submit(self):
    #         return False

    #     def __iter__(self):
    #         return iter(self._fields.values())

    # monkeypatch.setattr(
    #     "app.funds.funds_routes.generate_outflow_form",
    #     lambda labels: lambda: DummyForm(),
    # )
    monkeypatch.setattr(
        "app.funds.funds_routes.handle_outflow_form_submission",
        lambda form, date, sheet: None,
    )
    monkeypatch.setattr(
        "app.funds.funds_routes.populate_outflow_form_data",
        lambda form, date, sheet: None,
    )
    with app.test_request_context():
        url = url_for("funds.enter_outflow", date_string=date_string)

    response = fund_manager_client.post(url, data={})

    assert response.status_code == 302
    with app.test_request_context():
        remarks_url = url_for("funds.add_remarks", date_string=date_string)
    assert remarks_url in response.location


def test_enter_outflow_requires_login(app, client):
    param_date = datetime.date(2026, 1, 1)
    date_string = param_date.strftime("%d%m%Y")
    with app.test_request_context():
        url = url_for("funds.enter_outflow", date_string=date_string)
    response = client.get(url)
    assert response.status_code in (302, 401)
