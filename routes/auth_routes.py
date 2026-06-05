from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    flash,
    session
)

from models.auth import (
    create_user,
    get_user_by_email,
    verify_password
)

auth_bp = Blueprint(
    "auth",
    __name__
)

# ====================================
# SIGNUP
# ====================================

@auth_bp.route(
    "/signup",
    methods=["GET", "POST"]
)
def signup():

    if request.method == "POST":

        name = request.form.get(
            "name"
        )

        email = request.form.get(
            "email"
        )

        password = request.form.get(
            "password"
        )

        try:

            success = create_user(
                name,
                email,
                password
            )

            if not success:

                flash(
                    "Email already exists"
                )

                return redirect(
                    "/signup"
                )

            flash(
                "Signup successful"
            )

            return redirect(
                "/login"
            )

        except Exception as e:

            return (
                f"Signup Error: {str(e)}"
            )

    return render_template(
        "signup.html"
    )

# ====================================
# LOGIN
# ====================================

@auth_bp.route(
    "/login",
    methods=["GET", "POST"]
)
def login():

    if request.method == "POST":

        email = request.form.get(
            "email"
        )

        password = request.form.get(
            "password"
        )

        user = get_user_by_email(
            email
        )

        if not user:

            flash(
                "Email does not exist"
            )

            return redirect(
                "/login"
            )

        valid = verify_password(
            password,
            user["password"]
        )

        if not valid:

            flash(
                "Wrong password entered"
            )

            return redirect(
                "/login"
            )

        session["user_id"] = (
            user["id"]
        )

        session["user_name"] = (
            user["name"]
        )

        return redirect(
            "/"
        )

    return render_template(
        "login.html"
    )

# ====================================
# LOGOUT
# ====================================

@auth_bp.route("/logout")
def logout():

    session.clear()

    return redirect(
        "/login"
    )