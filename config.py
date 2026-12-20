import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY")

    WTF_CSRF_ENABLED = True
    SQLALCHEMY_DATABASE_URI = os.environ.get("SQLALCHEMY_DATABASE_URI")
    UPLOAD_FOLDER = os.environ.get("UPLOAD_FOLDER")
    UPLOAD_FOLDER_PATH = Path(UPLOAD_FOLDER)
    FLASK_ADMIN_FLUID_LAYOUT = True
    FLASK_ADMIN_SWATCH = "united"
 #   SERVER_NAME = os.environ.get("SERVER_NAME")
#    PREFERRED_URL_SCHEME = "https"
    CFAC_FLASK_DASHBOARD_URL = os.environ.get("CFAC_FLASK_DASHBOARD_URL")


class DevConfig(Config):
    # TESTING = True
    UPLOAD_FOLDER = "/home/jokerdino/Projects/data/"
    UPLOAD_FOLDER_PATH = Path(UPLOAD_FOLDER)

    SQLALCHEMY_RECORD_QUERIES = True
    DEBUG_TB_INTERCEPT_REDIRECTS = False


class TestConfig(Config):
    TESTING = True
    UPLOAD_FOLDER = "/home/jokerdino/Projects/data/"
    UPLOAD_FOLDER_PATH = Path(UPLOAD_FOLDER)

    SQLALCHEMY_RECORD_QUERIES = True
    DEBUG_TB_INTERCEPT_REDIRECTS = False

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "TEST_DATABASE_URL",
        "postgresql+psycopg://cfac_user:cfac_user@localhost:5432/cfac_test",
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    WTF_CSRF_ENABLED = False
