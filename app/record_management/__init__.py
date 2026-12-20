from flask import Blueprint

record_mgmt_bp = Blueprint("record_mgmt", __name__, template_folder="templates")

from app.record_management import routes
