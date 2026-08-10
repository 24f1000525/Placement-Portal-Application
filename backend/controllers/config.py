import os


class config:
    SECRET_KEY = "your_secret_key"
    SQLALCHEMY_DATABASE_URI = "sqlite:///placement_portal.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECURITY_PASSWORD_SALT = "your_password_salt"
    SECURITY_PASSWORD_HASH = "pbkdf2_sha512"
    CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
    CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/1")
    CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "120"))
    MAIL_HOST = os.getenv("MAIL_HOST", "localhost")
    MAIL_PORT = int(os.getenv("MAIL_PORT", "1025"))
    MAIL_SENDER = os.getenv("MAIL_SENDER", "placements@talentnest.local")
    ADMIN_REPORT_EMAIL = os.getenv("ADMIN_REPORT_EMAIL", "admin@example.com")
    # The externally reachable Flask server URL, used in links sent by workers.
    PUBLIC_BASE_URL = (os.getenv("PUBLIC_BASE_URL") or "http://localhost:5000").rstrip("/")
