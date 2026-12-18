from datetime import date

from sqlalchemy.orm import Mapped

from extensions import CreatedBy, CreatedOn, IntPK, UpdatedBy, UpdatedOn, db


class PaymentGatewayTieup(db.Model):
    id: Mapped[IntPK]

    name_of_head_office_department: Mapped[str | None]
    date_of_request_from_head_office_department: Mapped[date | None]
    name_of_tieup_partner: Mapped[str | None]
    similar_request_from_other_department: Mapped[bool | None]
    nodal_office_agree_for_pg_vender: Mapped[bool | None]
    mou_validity_date: Mapped[date | None]
    ro_code: Mapped[str | None]
    nodal_office_code: Mapped[str | None]
    nodal_office_name: Mapped[str | None]
    tieup_partner_id_for_bank_mandate: Mapped[str | None]
    date_informed_to_bank_for_bank_mandate: Mapped[date | None]
    date_of_receipt_of_bank_mandate_with_bank_seal: Mapped[date | None]
    date_bank_mandate_shared_with_pg_vendor: Mapped[date | None]
    payment_gateway_type: Mapped[str | None]
    mid_or_similar_id_as_per_pg_vendor: Mapped[str | None]
    old_mid_name: Mapped[str | None]
    date_of_receipt_of_staging_details: Mapped[date | None]
    date_of_sharing_staging_details_to_head_office_dept: Mapped[date | None]
    staging_details: Mapped[str | None]
    date_of_receipt_of_production_details: Mapped[date | None]
    production_details: Mapped[str | None]
    bank_account_details_where_credit_is_expected: Mapped[str | None]
    bank_name: Mapped[str | None]
    bank_account_number: Mapped[str | None]
    gl_code: Mapped[str | None]
    bank_code: Mapped[str | None]
    bank_branch_code: Mapped[str | None]
    whether_t_plus_one_transfer_happening: Mapped[bool | None]
    brs_done_upto: Mapped[date | None]
    spoc_name: Mapped[str | None]
    spoc_employee_number: Mapped[str | None]
    ro_spoc_email_address: Mapped[str | None]
    nodal_office_spoc_email_address: Mapped[str | None]
    nodal_office_gst_address: Mapped[str | None]
    date_of_bank_charges_jv_passed_to_nodal_office: Mapped[date | None]
    bank_mandate_file: Mapped[str | None]

    current_status: Mapped[str | None]

    date_created_date: Mapped[CreatedOn]
    date_updated_date: Mapped[UpdatedOn]

    created_by: Mapped[CreatedBy]
    updated_by: Mapped[UpdatedBy]
