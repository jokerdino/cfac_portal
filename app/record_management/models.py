from datetime import date

from sqlalchemy.orm import Mapped

from extensions import CreatedBy, CreatedOn, IntPK, UpdatedBy, UpdatedOn, db


class Record(db.Model):
    id: Mapped[IntPK]

    financial_year: Mapped[str | None]
    portfolio: Mapped[str | None]
    type_of_document: Mapped[str | None]
    particulars_of_document: Mapped[str | None]
    reference_number: Mapped[str | None]
    date_of_sending: Mapped[date | None]
    sender_employee_number: Mapped[str | None]
    sender_name: Mapped[str | None]
    carton_barcode: Mapped[str | None]
    file_barcode: Mapped[str | None]

    date_of_receipt: Mapped[date | None]
    receiver_employee_number: Mapped[str | None]
    receiver_name: Mapped[str | None]
    reasons_for_retrieval: Mapped[str | None]

    # meta data
    created_by: Mapped[CreatedBy]
    created_on: Mapped[CreatedOn]
    updated_by: Mapped[UpdatedBy]
    updated_on: Mapped[UpdatedOn]
