from db import get_connection

# =========================
# ADD TEMPLATE
# =========================
def add_template(
    name,
    category,
    header_type,
    header_content,
    body_text,
    user_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO templates(
            name,
            category,
            header_type,
            header_content,
            body_text,
            user_id
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            name,
            category,
            header_type,
            header_content,
            body_text,
            user_id
        )
    )

    conn.commit()

    conn.close()

# =========================
# GET TEMPLATES
# =========================

def get_templates(user_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT * FROM templates
        WHERE user_id = ?
        ORDER BY id DESC
        """,
        (user_id,)
    )

    templates = cursor.fetchall()

    conn.close()

    return templates

# =========================
# GET TEMPLATE BY ID
# =========================

def get_template_by_id(
    template_id,
    user_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT * FROM templates
        WHERE id = ?
        AND user_id = ?
        """,
        (
            template_id,
            user_id
        )
    )

    template = cursor.fetchone()

    conn.close()

    return template

# =========================
# DELETE TEMPLATE
# =========================

def delete_template(
    template_id,
    user_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM templates
        WHERE id = ?
        AND user_id = ?
        """,
        (
            template_id,
            user_id
        )
    )

    conn.commit()

    conn.close()