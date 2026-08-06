import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class TestConfig(Config):
    """Used only by tests/ — in-memory SQLite, no Postgres needed."""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"