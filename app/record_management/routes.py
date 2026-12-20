from datetime import datetime

import pandas as pd
from flask import redirect, render_template, url_for
from flask_login import current_user, login_required

from extensions import db
from services.audit import set_created_by, set_updated_by
from set_view_permissions import admin_required

from . import record_mgmt_bp
from .forms import RecordEditForm, UploadFileForm
from .models import Record


@record_mgmt_bp.route("/")
@login_required
@admin_required
def record_management_home():
    query = db.select(Record)
    records = db.session.scalars(query)
    col_names = [
        "financial_year",
        "portfolio",
        "type_of_document",
        "particulars_of_document",
        "reference_number",
        "date_of_sending",
        "sender_employee_number",
        "sender_name",
        "carton_barcode",
        "file_barcode",
        "date_of_receipt",
        "receiver_employee_number",
        "receiver_name",
        "reasons_for_retrieval",
    ]
    return render_template(
        "record_management_home.html",
        records=records,
        title="List of records",
        col_names=col_names,
    )


@record_mgmt_bp.route("/add", methods=["POST", "GET"])
@login_required
@admin_required
def record_management_add():
    form = RecordEditForm()
    if form.validate_on_submit():
        record = Record()
        form.populate_obj(record)
        set_created_by(record)
        db.session.add(record)
        db.session.commit()
        return redirect(url_for(".record_management_home"))
    return render_template(
        "record_management_form.html", form=form, title="Add new record"
    )


@record_mgmt_bp.route("/edit/<int:id>/", methods=["POST", "GET"])
@login_required
@admin_required
def record_management_edit(id):
    record = db.get_or_404(Record, id)
    form = RecordEditForm(obj=record)
    if form.validate_on_submit():
        form.populate_obj(record)
        set_updated_by(record)
        db.session.commit()
        return redirect(url_for(".record_management_home"))
    return render_template(
        "record_management_form.html", form=form, title="Edit record"
    )


@record_mgmt_bp.route("/bulk_upload/", methods=["POsT", "GET"])
@login_required
@admin_required
def record_management_bulk_upload():
    form = UploadFileForm()
    if form.validate_on_submit():
        df = pd.read_excel(form.data["file"])
        df.columns = df.columns.str.lower().str.strip().str.replace(" ", "_")

        df["date_of_sending"] = pd.to_datetime(df["date_of_sending"], errors="coerce")
        df["date_of_sending"] = df["date_of_sending"].dt.date  # convert to python date
        df["created_on"] = datetime.now()
        df["created_by"] = current_user.username

        db.session.execute(db.insert(Record), df.to_dict(orient="records"))
        db.session.commit()
        return redirect(url_for(".record_management_home"))

    return render_template(
        "record_management_form.html", form=form, title="Bulk upload records"
    )
