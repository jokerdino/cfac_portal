import re
import threading
from datetime import datetime
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
from flask import (
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    send_file,
    send_from_directory,
    url_for,
)
from flask_login import current_user, login_required
from sqlalchemy import event
from sqlalchemy.orm import Session
from sqlalchemy_continuum import version_class, versioning_manager
from werkzeug.utils import secure_filename

from app.contacts.contacts_model import Contacts
from app.users.mail_utils import send_email_async
from app.users.user_model import User
from extensions import db
from set_view_permissions import admin_required

from . import lien_bp
from .lien_forms import (
    ALLOWED_RO_CODES,
    ActiveLienForm,
    LienFormCFAC,
    LienFormHOTP,
    LienFormRO,
    LienStatusFilterForm,
    LienUploadForm,
)
from .lien_model import Lien, LienRegionalOfficeEmailAddress

VIEW_ALL = "View all"


def prepare_upload_document(lien, form) -> None:
    file_field_dictionary: dict[str : tuple(str, str, str)] = {
        "court_order_lien": (
            "court_order_lien_file",
            "court_order_lien",
            "court_order_lien",
        ),
        "court_order_dd": ("court_order_dd_file", "court_order_dd", "court_order_dd"),
        "lien_dd_reversal_order": (
            "lien_dd_reversal_order_file",
            "lien_dd_reversal_order",
            "lien_dd_reversal_order",
        ),
        "appeal_copy": ("appeal_copy_file", "appeal_copy", "appeal_copy"),
        "appeal_copy_2": ("appeal_copy_2_file", "appeal_copy_2", "appeal_copy_2"),
        "stay_order": ("stay_order_file", "stay_order", "stay_order"),
        "court_order_lien_reversal": (
            "court_order_lien_reversal_file",
            "court_order_lien_reversal",
            "court_order_lien_reversal",
        ),
        "court_order_dd_reversal": (
            "court_order_dd_reversal_file",
            "court_order_dd_reversal",
            "court_order_dd_reversal",
        ),
        "claim_disbursement_voucher": (
            "claim_disbursement_voucher_file",
            "claim_disbursement_voucher",
            "claim_disbursement_voucher",
        ),
    }
    for model_attribute, (
        field,
        document_type,
        folder_name,
    ) in file_field_dictionary.items():
        upload_document(lien, form, field, document_type, model_attribute, folder_name)


@lien_bp.route("/add", methods=["GET", "POST"])
@login_required
@admin_required
def lien_add():
    form = LienFormCFAC()
    if form.validate_on_submit():
        lien = Lien()
        form.populate_obj(lien)
        prepare_upload_document(lien, form)
        db.session.add(lien)
        db.session.commit()
        send_lien_email(lien)
        return redirect(url_for("lien.lien_view", lien_id=lien.id))
    return render_template("lien_edit.html", form=form, title="Add new lien")


@lien_bp.route("/email_address_upload", methods=["GET", "POST"])
@login_required
@admin_required
def lien_email_upload():
    form = LienUploadForm()
    if form.validate_on_submit():
        lien_file = form.lien_file.data

        try:
            df = pd.read_excel(lien_file, dtype={"ro_code": str, "case_number": str})
            df["ro_code"] = df["ro_code"].astype(str).str.zfill(6)

            # Insert valid rows
            records = df.to_dict(orient="records")

            db.session.add_all(LienRegionalOfficeEmailAddress(**row) for row in records)
            db.session.commit()

            flash(f"Successfully uploaded {len(df)} liens.", "success")

        except Exception as e:  # noqa: BLE001
            db.session.rollback()
            flash(f"Upload failed. Error: {e!s}", "danger")

        return redirect(url_for("lien.lien_email_upload"))

    return render_template("lien_bulk_upload.html", title="Upload Liens", form=form)


def fetch_recipient_email_addresses(ro_code: str) -> list[str]:
    regional_accountants = db.session.scalars(
        db.select(Contacts.email_address).where(
            Contacts.office_code == ro_code,
            Contacts.role.in_(
                [
                    "Regional Accountant",
                    "Second Officer",
                ]
            ),
        )
    )
    tp_email_address = db.session.scalars(
        db.select(LienRegionalOfficeEmailAddress.ro_email_address).where(
            LienRegionalOfficeEmailAddress.ro_code == ro_code
        )
    )

    recipients = [*regional_accountants, *tp_email_address]

    return recipients


def send_lien_email(lien):
    recipients: list[str] = fetch_recipient_email_addresses(lien.ro_code)

    attachments = []
    if lien.court_order_lien:
        file_path = (
            (current_app.config["UPLOAD_FOLDER_PATH"])
            / "lien"
            / "court_order_lien"
            / lien.court_order_lien
        )

        if file_path.exists():
            attachments.append(file_path)
        else:
            raise RuntimeError(f"File not found: {file_path}")
    html_body = render_template(
        "partials/lien_email_template.html",
        lien=lien,
    )
    app = current_app._get_current_object()
    subject = (
        f"Lien #{lien.id}: RO {lien.ro_code} - Lien marked for Rs. {lien.lien_amount}"
    )

    thread = threading.Thread(
        target=send_email_async,
        kwargs={
            "app": app,
            "subject": subject,
            "recipients": recipients,
            "cc": ["27629", "28156", "60722"],
            "bcc": ["44515"],
            "body": "Please view this email in HTML.",
            "html": html_body,
            "attachments": attachments,
        },
        daemon=True,
    )
    thread.start()


@lien_bp.route("/view/<int:lien_id>/", methods=["GET", "POST"])
@login_required
def lien_view(lien_id):
    lien = db.get_or_404(Lien, lien_id)
    lien.require_access(current_user)
    return render_template("lien_view.html", lien=lien)


@lien_bp.route("/log/<int:lien_id>/")
@login_required
def lien_log_view(lien_id):
    LienVersion = version_class(Lien)
    col_names = [col.key for col in Lien.__table__.columns]

    stmt = (
        db.select(LienVersion)
        .where(LienVersion.id == lien_id)
        .order_by(LienVersion.transaction_id.asc())
    )
    lien_log = db.session.scalars(stmt)
    return render_template(
        "lien_log_view.html", lien_log=lien_log, column_names=col_names, lien_id=lien_id
    )


@lien_bp.route("/api/edited_ids/")
@login_required
@admin_required
def lien_edited_ids():
    LienVersion = version_class(Lien)
    Transaction = versioning_manager.transaction_cls

    stmt = (
        db.select(
            Lien.id, LienVersion.transaction_id, Transaction.issued_at, User.username
        )
        .join(LienVersion, LienVersion.id == Lien.id)
        .join(Transaction, LienVersion.transaction_id == Transaction.id)
        .join(User, User.id == Transaction.user_id)
        .where(User.user_type != "admin")
        .order_by(Transaction.issued_at.desc())
    )

    rows = db.session.execute(stmt).mappings().all()

    return render_template(
        "partials/edited_ids.html",
        rows=rows,
    )


@lien_bp.get("/api/changes/<int:id>/<int:tx_id>/")
@login_required
@admin_required
def api_changes(id, tx_id):
    LienVersion = version_class(Lien)

    # Composite PK lookup
    version = db.get_or_404(LienVersion, (id, tx_id))

    diff = version.changeset or {}
    return render_template("partials/lien_changes.html", diff=diff, id=id)


@lien_bp.route("/edited_by_ro_users")
@login_required
@admin_required
def edited_by_ro_users():
    return render_template("edited_by_ro.html")


@lien_bp.route("/edit/<int:lien_id>/", methods=["GET", "POST"])
@login_required
def lien_edit(lien_id):
    lien = db.get_or_404(Lien, lien_id)
    lien.require_access(current_user)
    if current_user.user_type == "admin":
        form = LienFormCFAC(obj=lien)
    elif current_user.user_type in ["ro_motor_tp", "ro_user"]:
        if current_user.ro_code != lien.ro_code:
            return redirect(url_for("lien.lien_view", lien_id=lien.id))
        form = LienFormRO(obj=lien)

    elif current_user.user_type in ["ho_motor_tp"]:
        form = LienFormHOTP(obj=lien)
    else:
        flash("You are not authorized to edit this lien.", "danger")
        return redirect(url_for("lien.lien_view", lien_id=lien.id))
    form.model_obj = lien
    if form.validate_on_submit():
        form.populate_obj(lien)
        prepare_upload_document(lien, form)
        db.session.commit()
        return redirect(url_for("lien.lien_view", lien_id=lien.id))
    return render_template("lien_edit.html", form=form, lien=lien, title="Edit lien")


@lien_bp.get("/download/<int:lien_id>/<string:document_type>/")
@login_required
def download_document(document_type, lien_id):
    def get_document_path(lien, document_type):
        document_map = {
            "court_order_lien": lien.court_order_lien,
            "court_order_dd": lien.court_order_dd,
            "court_order_lien_reversal": lien.court_order_lien_reversal,
            "court_order_dd_reversal": lien.court_order_dd_reversal,
            "appeal_copy": lien.appeal_copy,
            "appeal_copy_2": lien.appeal_copy_2,
            "stay_order": lien.stay_order,
            "lien_dd_reversal_order": lien.lien_dd_reversal_order,
            "claim_disbursement_voucher": lien.claim_disbursement_voucher,
        }
        return document_map.get(document_type)

    lien = db.get_or_404(Lien, lien_id)
    lien.require_access(current_user)

    stored_filename = get_document_path(lien, document_type)
    if not stored_filename:
        abort(404)

    stored_path = Path(stored_filename)
    file_extension = stored_path.suffix

    download_name = (
        f"{document_type}_{lien.bank_name}_{lien.lien_amount}{file_extension}"
    )
    base_directory = (
        current_app.config.get("UPLOAD_FOLDER_PATH") / "lien" / document_type
    )

    return send_from_directory(
        directory=base_directory,
        path=stored_path.name,
        as_attachment=True,
        download_name=download_name,
    )


@lien_bp.route("/", methods=["POST", "GET"])
@login_required
def lien_list():
    query = db.select(Lien)

    if current_user.user_type in ["ro_motor_tp", "ro_user"]:
        query = query.where(Lien.ro_code == current_user.ro_code)

    form = LienStatusFilterForm()
    populate_status(query, form)

    if form.validate_on_submit():
        status = form.lien_status.data
        if status != VIEW_ALL:
            query = query.where(Lien.lien_status == status)

    liens = db.session.scalars(query)
    column_names = [column.name for column in Lien.__table__.columns][0:38]
    return render_template(
        "lien_list.html", lien_list=liens, column_names=column_names, form=form
    )


def populate_status(stmt, form, view_all=True):
    subq = stmt.subquery()

    status_list = db.session.scalars(
        db.select(db.distinct(subq.c.lien_status)).order_by(subq.c.lien_status)
    ).all()

    if view_all:
        form.lien_status.choices = [VIEW_ALL] + status_list
    else:
        form.lien_status.choices = status_list


@lien_bp.route("/review", methods=["POST", "GET"])
@login_required
@admin_required
def lien_list_review():
    review_query = db.select(Lien).where(
        db.or_(
            db.and_(
                Lien.lien_status == "Lien exists",
                Lien.court_order_lien_reversal.is_not(None),
            ),
            db.and_(
                Lien.lien_status == "DD issued",
                Lien.court_order_dd_reversal.is_not(None),
            ),
        )
    )

    form = LienStatusFilterForm()
    populate_status(review_query, form)

    if form.validate_on_submit():
        status = form.lien_status.data
        if status != "View all":
            review_query = review_query.where(Lien.lien_status == status)
    liens = db.session.scalars(review_query)
    column_names = [column.name for column in Lien.__table__.columns][0:38]
    return render_template(
        "lien_list.html", lien_list=liens, column_names=column_names, form=form
    )


@event.listens_for(Session, "before_flush")
def mark_duplicates(session, flush_context=None, instances=None):
    # Handle new and dirty Lien objects
    liens_to_check = [
        obj
        for obj in session.new.union(session.dirty)
        if isinstance(obj, Lien) and session.is_modified(obj, include_collections=False)
    ]

    for obj in liens_to_check:
        # Query other liens with same amount (exclude current obj by identity)
        existing_liens = session.scalars(
            db.select(Lien).where(
                Lien.lien_amount == obj.lien_amount,
                Lien.id.isnot(None),  # exclude transient objects
                Lien.id != obj.id if obj.id else True,  # sanity guard
            )
        ).all()

        # Update duplicate marker flags
        is_duplicate = len(existing_liens) > 0
        obj.is_duplicate = is_duplicate

        if is_duplicate:
            for lien in existing_liens:
                lien.is_duplicate = True


@lien_bp.route("/duplicates", methods=["GET"])
@login_required
@admin_required
def lien_duplicates():
    query = db.select(Lien).where(Lien.is_duplicate)

    liens = db.session.scalars(query)
    column_names = [column.name for column in Lien.__table__.columns][0:38]

    show_checkbox = True
    return render_template(
        "lien_list.html",
        lien_list=liens,
        column_names=column_names,
        show_checkbox=show_checkbox,
    )


@lien_bp.route("/duplicates/mark_as_not_duplicate/", methods=["POST"])
@login_required
@admin_required
def mark_lien_as_not_duplicates():
    selected_ids = request.form.getlist("selected_ids")
    selected_ids = [int(i) for i in selected_ids]
    if not selected_ids:
        flash("No rows selected", "warning")
        return redirect(url_for("lien.lien_duplicates"))

    stmt = db.update(Lien).where(Lien.id.in_(selected_ids)).values(is_duplicate=False)

    db.session.execute(stmt)
    db.session.commit()
    flash(f"{len(selected_ids)} rows marked as not duplicate", "success")
    return redirect(url_for("lien.lien_duplicates"))


@lien_bp.route("/upload", methods=["GET", "POST"])
@login_required
@admin_required
def lien_bulk_upload():
    form = LienUploadForm()
    if form.validate_on_submit():
        lien_file = form.lien_file.data

        try:
            df = pd.read_excel(lien_file, dtype={"ro_code": str, "case_number": str})
            df["ro_code"] = df["ro_code"].astype(str).str.zfill(6)

            df = df.where(pd.notnull(df), None)
            df = df.replace({pd.NaT: None, np.nan: None})
            ro_codes_in_file = set(df["ro_code"].dropna())
            invalid_codes = ro_codes_in_file - ALLOWED_RO_CODES

            if invalid_codes:
                flash(
                    f"Upload failed. Invalid RO codes found: {', '.join(invalid_codes)}",
                    "danger",
                )
                return redirect(url_for("lien.lien_bulk_upload"))

            # Check for duplicates

            # mark duplicate within the file
            df["is_duplicate"] = df.duplicated(subset=["lien_amount"], keep=False)

            # mark duplicate in the database
            upload_amounts = set(df["lien_amount"].dropna())
            stmt = (
                db.update(Lien)
                .where(Lien.lien_amount.in_(upload_amounts))
                .values(is_duplicate=True)
            )

            db.session.execute(stmt)
            db.session.commit()

            # Insert valid rows
            records = df.to_dict(orient="records")

            # ORM aware bulk insert
            # for marking duplicate entries
            db.session.add_all(Lien(**row) for row in records)
            db.session.commit()

            flash(f"Successfully uploaded {len(df)} liens.", "success")

        except Exception as e:  # noqa: BLE001
            db.session.rollback()
            flash(f"Upload failed. Error: {e!s}", "danger")

        return redirect(url_for("lien.lien_bulk_upload"))

    return render_template("lien_bulk_upload.html", title="Upload Liens", form=form)


def upload_document(
    model_object, form, field, document_type, model_attribute, folder_name
):
    """
    Uploads a document to the folder specified by folder_name and saves the filename to the object.

    :param object: The object to save the filename to
    :param form: The form containing the file to upload
    :param field: The name of the field in the form containing the file to upload
    :param document_type: The type of document being uploaded (e.g. "statement", "confirmation")
    :param model_attribute: The name of the attribute in the object to save the filename to
    :param folder_name: The folder to save the document in
    """
    upload_root = current_app.config.get("UPLOAD_FOLDER_PATH")
    folder_path = upload_root / "lien" / folder_name

    folder_path.mkdir(parents=True, exist_ok=True)
    file = form.data.get(field)

    if file:
        filename = secure_filename(file.filename)
        file_extension = Path(filename).suffix
        document_filename = f"{document_type}_{datetime.now().strftime('%d%m%Y %H%M%S')}{file_extension}"

        file.save(folder_path / document_filename)

        setattr(model_object, model_attribute, document_filename)


@lien_bp.route("/dashboard", methods=["GET", "POST"])
@login_required
def lien_dashboard():
    # 1. Get distinct statuses
    lien_statuses = db.session.scalars(
        db.select(Lien.lien_status).distinct().order_by(Lien.lien_status)
    ).all()

    # 2. Build dynamic case statements
    status_columns = []
    status_labels = {}  # mapping from original -> sanitized
    for status in lien_statuses:
        safe_status = sanitize_status(status)
        status_labels[status] = safe_status

        col_count = db.func.count(db.case((Lien.lien_status == status, 1))).label(
            f"count_{safe_status}"
        )
        col_sum = db.func.sum(
            db.case((Lien.lien_status == status, Lien.lien_amount), else_=0)
        ).label(f"sum_{safe_status}")
        status_columns.extend([col_count, col_sum])

    # 3. Build main query
    query = (
        db.select(
            Lien.ro_code,
            Lien.bank_name,
            Lien.account_number,
            *status_columns,
            db.func.count(Lien.id).label("total_count"),
            db.func.sum(Lien.lien_amount).label("total_amount"),
        )
        .group_by(Lien.ro_code, Lien.bank_name, Lien.account_number)
        .order_by(Lien.ro_code, Lien.bank_name, Lien.account_number)
    )

    # 4. Apply filter for RO users
    if current_user.user_type in ["ro_motor_tp", "ro_user"]:
        query = query.where(Lien.ro_code == current_user.ro_code)
    lien_query = db.session.execute(query)
    return render_template(
        "lien_dashboard.html",
        lien_data=lien_query,
        lien_statuses=lien_statuses,
        status_labels=status_labels,
    )


@lien_bp.route("/reports", methods=["GET", "POST"])
@login_required
@admin_required
def lien_reports():
    form = LienStatusFilterForm()
    query = db.select(Lien)
    ROUND_OFF = 100_000
    populate_status(query, form, view_all=False)

    status = form.lien_status.data if form.validate_on_submit() else "DD issued"

    report_query, bank_labels = prepare_summary_query(
        ALLOWED_RO_CODES, status, ROUND_OFF
    )
    # query = query.where(Lien.lien_status == status)

    # subq = query.subquery()
    # bank_names = db.session.scalars(
    #     db.select(db.distinct(subq.c.bank_name)).order_by(subq.c.bank_name)
    # ).all()

    # bank_columns = []
    # bank_labels = {}  # mapping from original -> sanitized
    # for bank in bank_names:
    #     safe_bank = sanitize_status(bank)
    #     bank_labels[bank] = safe_bank

    #     col_count = db.func.sum(db.case((subq.c.bank_name == bank, 1), else_=0)).label(
    #         f"count_{safe_bank}"
    #     )

    #     col_sum = (
    #         db.func.sum(
    #             db.case((subq.c.bank_name == bank, subq.c.lien_amount), else_=0)
    #         )
    #         / ROUND_OFF
    #     ).label(f"sum_{safe_bank}")
    #     bank_columns.extend([col_count, col_sum])

    # report_query = (
    #     db.select(
    #         subq.c.ro_code,
    #         subq.c.ro_name,
    #         *bank_columns,
    #         db.func.count(subq.c.id).label("total_count"),
    #         (db.func.sum(subq.c.lien_amount) / ROUND_OFF).label("total_amount"),
    #     )
    #     .group_by(subq.c.ro_name, subq.c.ro_code)
    #     .order_by(subq.c.ro_code)
    # )

    lien_query = db.session.execute(report_query).all()
    return render_template(
        "lien_reports.html",
        lien_data=lien_query,
        # bank_names=bank_names,
        bank_labels=bank_labels,
        form=form,
        status=status,
    )


def sanitize_status(status: str) -> str:
    """Make status safe for SQLAlchemy labels (replace spaces, special chars)."""
    if status:
        return re.sub(r"\W+", "_", status.strip())
    else:
        return ""


@lien_bp.context_processor
def get_duplicate_count():
    duplicate_count = db.session.scalar(
        db.select(db.func.count()).select_from(Lien).where(Lien.is_duplicate)
    )
    lien_query = db.select(Lien).where(
        (Lien.lien_status == "Lien exists")
        & (Lien.court_order_lien_reversal.is_not(None))
    )
    dd_query = db.select(Lien).where(
        (Lien.lien_status == "DD issued") & (Lien.court_order_dd_reversal.is_not(None))
    )
    union_query = db.union_all(lien_query, dd_query)

    review_count = db.session.scalar(
        db.select(db.func.count()).select_from(union_query.subquery())
    )

    return {"duplicate_count": duplicate_count, "review_count": review_count}


@lien_bp.get("/fetch-ro-name")
@login_required
def fetch_ro_name():
    office_code = request.args.get("office_code")

    if office_code == "Select RO Code":
        return {"ro_name": ""}
    ro_name = (
        (
            db.session.execute(
                db.select(LienRegionalOfficeEmailAddress.ro_name).where(
                    LienRegionalOfficeEmailAddress.ro_code == office_code
                )
            )
        )
        .mappings()
        .first()
    )

    return dict(ro_name)


@lien_bp.route("/reports/active_liens/", methods=["GET", "POST"])
@login_required
@admin_required
def fetch_active_liens():
    form = ActiveLienForm()
    if form.validate_on_submit():
        ro_list = form.ro_list.data
        status = form.filter_status.data
        round_off = form.round_off.data
        ro_wise_query = prepare_ro_lien_list(ro_list, status, round_off)

        summary_query, bank_labels = prepare_summary_query(ro_list, status, round_off)

        if form.download.data:
            with db.engine.connect() as conn:
                df_details = pd.read_sql(ro_wise_query, conn)
                df_summary = pd.read_sql(summary_query, conn)

            output = prepare_excel_output(df_summary, df_details)

            filename = f"Active_liens_{datetime.now().strftime('%Y%m%d%H%M%S')}.xlsx"
            return send_file(
                output,
                download_name=filename,
                as_attachment=True,
            )
        elif form.view.data:
            ro_wise_details = db.session.execute(ro_wise_query)
            summary_details = db.session.execute(summary_query)
            return render_template(
                "lien_active_lien_report.html",
                form=form,
                title="Active Liens",
                ro_wise_details=ro_wise_details,
                summary_details=summary_details,
                bank_labels=bank_labels,
            )

    return render_template(
        "lien_active_lien_report.html",
        form=form,
        title="Active Liens",
    )


def prepare_excel_output(df_summary, df_details) -> BytesIO:
    output = BytesIO()
    with pd.ExcelWriter(output) as writer:
        df_summary.columns = df_summary.columns.str.replace("_", " ").str.upper()
        df_details.columns = df_details.columns.str.replace("_", " ").str.upper()
        df_summary.to_excel(writer, sheet_name="Summary", index=False)
        df_details.to_excel(writer, sheet_name="Details", index=False)
        writer.sheets["Summary"].autofit()
        writer.sheets["Details"].autofit()

    output.seek(0)
    return output


def prepare_ro_lien_list(ro_list, status, round_off):
    ro_wise_details = (
        db.select(
            Lien.ro_code,
            Lien.ro_name,
            Lien.bank_name,
            Lien.account_number,
            Lien.lien_status,
            (Lien.lien_amount / round_off).label("lien_amount"),
            Lien.lien_date,
            Lien.case_number,
        )
        .where(Lien.lien_status == status, Lien.ro_code.in_(ro_list))
        .order_by(Lien.ro_code, Lien.lien_date)
    )

    return ro_wise_details


def get_distinct_bank_names(status, ro_list):
    bank_names = db.session.scalars(
        db.select(Lien.bank_name)
        .where(Lien.lien_status == status, Lien.ro_code.in_(ro_list))
        .distinct()
        .order_by(Lien.bank_name)
    ).all()
    return bank_names


def build_bank_columns(bank_names, round_off):
    bank_columns = []

    for bank in bank_names:
        label = sanitize_status(bank)
        col_count = db.func.sum(db.case((Lien.bank_name == bank, 1), else_=0)).label(
            f"count_{label}"
        )
        col_sum = (
            db.func.sum(db.case((Lien.bank_name == bank, Lien.lien_amount), else_=0))
            / round_off
        ).label(f"sum_{label}")
        bank_columns.extend([col_count, col_sum])
    return bank_columns


def prepare_summary_query(ro_list, status, round_off):
    bank_names = get_distinct_bank_names(status, ro_list)
    bank_labels = {bank: sanitize_status(bank) for bank in bank_names}
    bank_columns = build_bank_columns(bank_names, round_off)
    report_query = (
        db.select(
            Lien.ro_code,
            Lien.ro_name,
            *bank_columns,
            db.func.count(Lien.id).label("total_count"),
            (db.func.sum(Lien.lien_amount) / round_off).label("total_amount"),
        )
        .where(Lien.lien_status == status, Lien.ro_code.in_(ro_list))
        .group_by(Lien.ro_name, Lien.ro_code)
        .order_by(Lien.ro_code)
    )

    return report_query, bank_labels
