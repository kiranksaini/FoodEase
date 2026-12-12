import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE_DIR = os.path.join(BASE_DIR, "database")

os.makedirs(DATABASE_DIR, exist_ok=True)


class Config:
    # Security
    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "foodease_development_secret_key"
    )

    # Database
    SQLALCHEMY_DATABASE_URI = (
        "sqlite:///" +
        os.path.join(DATABASE_DIR, "food_ordering.db")
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Gmail configuration
    MAIL_SERVER = "smtp.gmail.com"
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = os.getenv("MAIL_USERNAME")
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")
    MAIL_DEFAULT_SENDER = os.getenv("MAIL_USERNAME")
    
        # Razorpay Payment Gateway
    RAZORPAY_KEY_ID = os.getenv("RAZORPAY_KEY_ID")
    RAZORPAY_KEY_SECRET = os.getenv("RAZORPAY_KEY_SECRET")