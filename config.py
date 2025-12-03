import os

class Config:
    # Use SQLite for testing
    SQLALCHEMY_DATABASE_URI = 'sqlite:///server.db'

    # MySQL config (uncomment to use in production)
    # SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URI', 'mysql+pymysql://user:pass@localhost/server_db')

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.getenv('SECRET_KEY', 'supersecret')
