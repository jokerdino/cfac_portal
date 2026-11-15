from datetime import date

from flask import abort
from sqlalchemy.orm import Mapped, mapped_column, validates
from sqlalchemy_continuum import make_versioned
from sqlalchemy_continuum.plugins import FlaskPlugin

from extensions import CreatedBy, CreatedOn, IntPK, UpdatedBy, UpdatedOn, db

make_versioned(plugins=[FlaskPlugin()])
ALLOWED_RO_CODES = {
    "010000",
    "020000",
    "030000",
    "040000",
    "050000",
    "060000",
    "070000",
    "080000",
    "090000",
    "100000",
    "110000",
    "120000",
    "130000",
    "140000",
    "150000",
    "160000",
    "170000",
    "180000",
    "190000",
    "200000",
    "210000",
    "220000",
    "230000",
    "240000",
    "250000",
    "260000",
    "270000",
    "280000",
    "290000",
    "300000",
    "500100",
    "500200",
    "500300",
    "500400",
    "500500",
    "500700",
}

ro_choices = sorted(ALLOWED_RO_CODES)


class Lien(db.Model):
    __versioned__ = {}
    id: Mapped[IntPK]

    bank_name: Mapped[str | None]
    account_number: Mapped[str | None]

    ro_name: Mapped[str | None]
    ro_code: Mapped[str | None]
    lien_amount: Mapped[float | None] = mapped_column(db.Numeric(15, 2))
    lien_date: Mapped[date | None]
    court_order_lien: Mapped[str | None]

    dd_amount: Mapped[float | None] = mapped_column(db.Numeric(15, 2))
    dd_date: Mapped[date | None]
    court_order_dd: Mapped[str | None]
    bank_remarks: Mapped[str | None] = mapped_column(db.Text)
    action_taken_by_banker: Mapped[str | None] = mapped_column(db.Text)

    department: Mapped[str | None]
    court_name: Mapped[str | None]
    case_number: Mapped[str | None]
    case_title: Mapped[str | None]
    mact_number: Mapped[str | None]
    petitioner_name: Mapped[str | None]

    date_of_lien_order: Mapped[date | None]
    claim_already_paid_by_hub_office: Mapped[str | None]
    claim_number: Mapped[str | None]
    date_of_claim_registration: Mapped[date | None]
    claim_disbursement_voucher: Mapped[str | None]

    lien_dd_reversal_order: Mapped[str | None]
    lien_status: Mapped[str | None]
    appeal_given: Mapped[str | None]
    appeal_copy: Mapped[str | None]
    appeal_given_2: Mapped[str | None]
    appeal_copy_2: Mapped[str | None]
    stay_obtained: Mapped[str | None]
    stay_order: Mapped[str | None]
    claim_accounting_voucher_number: Mapped[str | None]

    claim_accounting_voucher_date: Mapped[date | None]

    ro_remarks: Mapped[str | None] = mapped_column(db.Text)
    ho_tp_remarks: Mapped[str | None] = mapped_column(db.Text)

    court_order_lien_reversal: Mapped[str | None]
    court_order_dd_reversal: Mapped[str | None]

    created_by: Mapped[CreatedBy]
    created_on: Mapped[CreatedOn]

    updated_by: Mapped[UpdatedBy]
    updated_on: Mapped[UpdatedOn]

    is_duplicate: Mapped[bool] = mapped_column(default=False)

    @validates("ro_code")
    def validate_ro_code(self, key, value):
        if value not in ALLOWED_RO_CODES:
            raise ValueError(f"Invalid RO code: {value}. Allowed: {ALLOWED_RO_CODES}")
        return value

    def has_access(self, user) -> bool:
        role = user.user_type

        if role in ["admin", "ho_motor_tp"]:
            return True

        if role in ["ro_user", "ro_motor_tp"]:
            return user.ro_code == self.ro_code

        return False

    def require_access(self, user):
        if not self.has_access(user):
            abort(404)


class LienRegionalOfficeEmailAddress(db.Model):
    id: Mapped[IntPK]

    ro_code: Mapped[str | None]
    ro_name: Mapped[str | None]

    ro_email_address: Mapped[str | None]

    created_by: Mapped[CreatedBy]
    created_on: Mapped[CreatedOn]

    updated_by: Mapped[UpdatedBy]
    updated_on: Mapped[UpdatedOn]


db.configure_mappers()
