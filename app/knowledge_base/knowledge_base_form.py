from flask_wtf import FlaskForm
from flask_wtf.file import FileField
from wtforms import RadioField, SelectChoice, SelectField, StringField
from wtforms.validators import DataRequired

topic_list: list[str] = [
    "Coinsurance",
    "GST",
    "TDS",
    "POS",
    "DQR",
    "BBPS",
    "Asset module",
    "Foreign Remittance",
    "General",
    "E-formats",
    "BAP",
    "NEFT portal",
    "FCS",
    "ERF",
    "Payment gateway",
    "Payments",
    "Receipts",
    "BRS",
    "Centralised Cheques",
    "Penny drop",
    "Miscellaneous",
    "Lien",
    "Foreign payments",
    "Employee advances",
    "Public disclosures",
    "CFAC portal",
]

topic_list.sort()


class KnowledgeBaseForm(FlaskForm):
    topic = SelectField(choices=topic_list, validators=[DataRequired()])
    title = StringField(validators=[DataRequired()])
    knowledge_base_document = FileField("Upload document", validators=[DataRequired()])
    is_visible = RadioField(
        "To be accessed by",
        choices=[SelectChoice(False, "Head Office"), SelectChoice(True, "Everyone")],
        default=False,
        validators=[DataRequired()],
    )
    status = RadioField(
        "Current status",
        choices=[
            SelectChoice(True, "Relevant"),
            SelectChoice(False, "No longer relevant"),
        ],
        default=True,
        validators=[DataRequired()],
    )
