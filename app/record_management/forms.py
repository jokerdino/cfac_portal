from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileRequired
from wtforms import DateField, StringField, TextAreaField
from wtforms.validators import DataRequired, Optional


class UploadFileForm(FlaskForm):
    file = FileField("File", validators=[FileRequired()])


class RecordEditForm(FlaskForm):
    financial_year = StringField(validators=[DataRequired()])
    portfolio = StringField(validators=[DataRequired()])
    type_of_document = StringField(validators=[DataRequired()])
    particulars_of_document = StringField(validators=[DataRequired()])
    date_of_sending = DateField(validators=[DataRequired()])
    sender_employee_number = StringField(validators=[DataRequired()])
    sender_name = StringField(validators=[DataRequired()])
    carton_barcode = StringField(validators=[DataRequired()])
    file_barcode = StringField(validators=[DataRequired()])

    date_of_receipt = DateField(validators=[Optional()])
    receiver_employee_number = StringField(validators=[Optional()])
    receiver_name = StringField(validators=[Optional()])
    reasons_for_retrival = TextAreaField(validators=[Optional()])
