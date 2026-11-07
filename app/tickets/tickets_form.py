from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    EmailField,
    SelectChoice,
    SelectField,
    StringField,
    TextAreaField,
)
from wtforms.validators import DataRequired


class TicketsForm(FlaskForm):
    regional_office_code = StringField(validators=[DataRequired()])
    office_code = StringField(validators=[DataRequired()])
    ticket_number = StringField("Enter HPSM Ticket number", validators=[DataRequired()])
    contact_person = StringField("Contact person name", validators=[DataRequired()])
    contact_mobile_number = StringField(
        "Contact mobile number", validators=[DataRequired()]
    )

    contact_email_address = EmailField(
        "Contact email address", validators=[DataRequired()]
    )
    department = SelectField(
        "Select department",
        choices=[
            SelectChoice("Coinsurance", "Coinsurance"),
            SelectChoice("GST", "GST"),
            SelectChoice("TDS", "TDS"),
            SelectChoice("Payment gateway", "Payment gateway"),
            SelectChoice("Centralised cheque", "Centralised cheque"),
            SelectChoice("Claims", "Claims"),
            SelectChoice(
                "Voucher cancellation",
                "Voucher cancellation (other than centralised SWD)",
            ),
            SelectChoice("NEFT rejection", "NEFT rejection"),
            SelectChoice("JV for blocked GL codes", "JV for blocked GL codes"),
            SelectChoice("Others", "Others"),
        ],
    )
    status = SelectField(
        "Status",
        choices=[
            "Pending for CFAC approval",
            "Clarification to be provided by RO or OO",
            "Approval provided by CFAC",
            "Resolved",
            "No longer relevant",
        ],
    )
    initial_remarks = TextAreaField("Remarks")
    regional_incharge_approval = BooleanField(
        "Regional Incharge approval is available",
        validators=[DataRequired()],
        render_kw={"class": "is-large-checkbox"},
    )


class TicketFilterForm(FlaskForm):
    department = SelectField()


class TicketDashboardForm(FlaskForm):
    status = SelectField(
        choices=[
            "View all",
            "Pending for CFAC approval",
            "Clarification to be provided by RO or OO",
            "Approval provided by CFAC",
            "Resolved",
            "No longer relevant",
        ],
        default="Pending for CFAC approval",
    )
