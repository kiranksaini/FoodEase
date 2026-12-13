from extensions import mail
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
   
)

from flask_login import login_user, logout_user, login_required
import os
import resend
from werkzeug.security import generate_password_hash, check_password_hash

from models.models import db, User

import secrets


# =========================================================
# AUTHENTICATION BLUEPRINT
# =========================================================

auth = Blueprint("auth", __name__)


# =========================================================
# SEND VERIFICATION EMAIL
# =========================================================

def send_verification_email(user):

    # Generate a secure verification token
    token = secrets.token_urlsafe(32)

    # Save token in database
    user.verification_token = token
    db.session.commit()

    # Create verification URL
    verification_link = url_for(
        "auth.verify_email",
        token=token,
        _external=True
    )

    # Get Resend API key
    api_key = os.getenv("RESEND_API_KEY")

    if not api_key:
        raise Exception("RESEND_API_KEY is missing!")

    # Configure Resend
    resend.api_key = api_key

    # Email content
    email_body = f"""
    <h2>Welcome to FoodEase, {user.name}!</h2>

    <p>Thank you for creating your FoodEase account.</p>

    <p>Please click the button below to verify your email address.</p>

    <a href="{verification_link}"
       style="
       display:inline-block;
       padding:12px 24px;
       background-color:#f26b21;
       color:white;
       text-decoration:none;
       border-radius:6px;
       ">
       Verify My Email
    </a>

    <p>If the button does not work, use this link:</p>

    <p>{verification_link}</p>

    <p>Regards,<br>FoodEase Team</p>
    """

    # Send email using Resend
    response = resend.Emails.send({
        "from": "FoodEase <onboarding@resend.dev>",
        "to": [user.email],
        "subject": "Verify Your FoodEase Account",
        "html": email_body
    })

    print("RESEND EMAIL SENT:", response)


# =========================================================
# SIGNUP
# =========================================================

@auth.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        # Get form data
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        # -------------------------------------------------
        # Validate fields
        # -------------------------------------------------

        if not name or not email or not password:

            flash(
                "Please fill in all fields.",
                "error"
            )

            return redirect(url_for("auth.signup"))

        # -------------------------------------------------
        # Check if email already exists
        # -------------------------------------------------

        existing_user = User.query.filter_by(
            email=email
        ).first()

        if existing_user:

            print("=" * 60)
            print("SIGNUP ERROR: EMAIL ALREADY EXISTS")
            print("EMAIL:", email)
            print("=" * 60)

            flash(
                "An account with this email already exists.",
                "error"
            )

            return redirect(
                url_for("auth.signup")
            )

        # -------------------------------------------------
        # Hash password
        # -------------------------------------------------

        hashed_password = generate_password_hash(
            password
        )

        # -------------------------------------------------
        # Create new user
        # -------------------------------------------------

        user = User(
            name=name,
            email=email,
            password=hashed_password,
            role="customer",
            email_verified=False
        )

        # Add user to database
        db.session.add(user)

        try:

            db.session.commit()

            print("=" * 60)
            print("USER CREATED SUCCESSFULLY")
            print("NAME:", name)
            print("EMAIL:", email)
            print("=" * 60)

        except Exception as error:

            db.session.rollback()

            print("=" * 60)
            print("DATABASE ERROR DURING SIGNUP")
            print("ERROR:", repr(error))
            print("=" * 60)

            flash(
                "Something went wrong while creating your account.",
                "error"
            )

            return redirect(
                url_for("auth.signup")
            )

        # -------------------------------------------------
        # Send verification email
        # -------------------------------------------------

        try:

            send_verification_email(user)

            print("=" * 60)
            print("VERIFICATION EMAIL SENT SUCCESSFULLY")
            print("TO:", email)
            print("=" * 60)

            flash(
                "Account created! Please check your Gmail "
                "to verify your email.",
                "success"
            )

        except Exception as error:

            print("=" * 60)
            print("EMAIL ERROR:", repr(error))
            print("=" * 60)

            # Delete user because verification email failed
            try:

                db.session.delete(user)
                db.session.commit()

            except Exception as delete_error:

                db.session.rollback()

                print(
                    "ERROR REMOVING USER:",
                    repr(delete_error)
                )

            flash(
                "We couldn't send the verification email. "
                "Please check the Gmail configuration.",
                "error"
            )

            return redirect(
                url_for("auth.signup")
            )

        # -------------------------------------------------
        # Show verification notice
        # -------------------------------------------------

        return render_template(
            "verify_notice.html",
            email=email
        )

    # GET request
    return render_template("signup.html")


# =========================================================
# VERIFY EMAIL
# =========================================================

@auth.route("/verify/<token>")
def verify_email(token):

    user = User.query.filter_by(
        verification_token=token
    ).first()

    # Invalid verification link
    if not user:
        return render_template(
            "verification_result.html",
            success=False
        )

    # Verify email
    user.email_verified = True
    user.verification_token = None

    db.session.commit()

    print("=" * 60)
    print("EMAIL VERIFIED SUCCESSFULLY")
    print("EMAIL:", user.email)
    print("=" * 60)

    # Automatically log the user in
    login_user(user)

    # Send user directly to Explore
    return redirect(url_for("customer.explore"))
    # Verify user
    user.email_verified = True

    # Remove token so it cannot be reused
    user.verification_token = None

    db.session.commit()

    print("=" * 60)
    print("EMAIL VERIFIED SUCCESSFULLY")
    print("EMAIL:", user.email)
    print("=" * 60)

    return render_template(
        "verification_result.html",
        success=True,
        message="Your email has been verified successfully!"
    )


# =========================================================
# LOGIN
# =========================================================

@auth.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        # Get login details
        email = request.form.get(
            "email",
            ""
        ).strip().lower()

        password = request.form.get(
            "password",
            ""
        )

        # -------------------------------------------------
        # Find user
        # -------------------------------------------------

        user = User.query.filter_by(
            email=email
        ).first()

        if not user:

            print("LOGIN FAILED: USER NOT FOUND")

            flash(
                "Invalid email or password.",
                "error"
            )

            return redirect(
                url_for("auth.login")
            )

        # -------------------------------------------------
        # Check password
        # -------------------------------------------------

        if not check_password_hash(
            user.password,
            password
        ):

            print("LOGIN FAILED: WRONG PASSWORD")

            flash(
                "Invalid email or password.",
                "error"
            )

            return redirect(
                url_for("auth.login")
            )

        # -------------------------------------------------
        # Check email verification
        # -------------------------------------------------

        if not user.email_verified:

            print(
                "LOGIN BLOCKED: EMAIL NOT VERIFIED"
            )

            flash(
                "Please verify your email before logging in.",
                "error"
            )

            return redirect(
                url_for("auth.login")
            )

        # -------------------------------------------------
        # Login user
        # -------------------------------------------------

        login_user(user)

        print("=" * 60)
        print("LOGIN SUCCESSFUL")
        print("EMAIL:", email)
        print("=" * 60)

        return redirect(
            url_for("home")
        )

    # GET request
    return render_template("login.html")


# =========================================================
# LOGOUT
# =========================================================

@auth.route("/logout")
@login_required
def logout():

    logout_user()

    flash(
        "You have been logged out successfully.",
        "success"
    )

    return redirect(
        url_for("auth.login")
    )