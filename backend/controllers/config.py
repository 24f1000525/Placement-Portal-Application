class config:
    SECRET_KEY = "your_secret_key"
    SQLALCHEMY_DATABASE_URI = "sqlite:///placement_portal.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECURITY_PASSWORD_SALT = "your_password_salt"
    SECURITY_PASSWORD_HASH = "pbkdf2_sha512"
    