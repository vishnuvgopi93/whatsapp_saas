from db import get_connection

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

# =========================
# CREATE USER
# =========================

def create_user(
    name,
    email,
    password
):

    conn = get_connection()

    cursor = conn.cursor()

    # CHECK EXISTING EMAIL
    cursor.execute(
        """
        SELECT * FROM users
        WHERE email = ?
        """,
        (email,)
    )

    existing_user = (
        cursor.fetchone()
    )

    if existing_user:

        conn.close()

        return False

    hashed_password = (
        generate_password_hash(
            password
        )
    )

    cursor.execute(
        """
        INSERT INTO users(
            name,
            email,
            password
        )
        VALUES (?, ?, ?)
        """,
        (
            name,
            email,
            hashed_password
        )
    )

    conn.commit()

    conn.close()

    return True

# =========================
# GET USER
# =========================

def get_user_by_email(email):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT * FROM users
        WHERE email = ?
        """,
        (email,)
    )

    user = cursor.fetchone()

    conn.close()

    return user

# =========================
# VERIFY PASSWORD
# =========================

def verify_password(
    plain_password,
    hashed_password
):

    return check_password_hash(
        hashed_password,
        plain_password
    )