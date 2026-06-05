from db import get_connection
from services.phone_utils import (
    normalize_phone
)
from datetime import (
    datetime,
    timedelta
)

# ====================================
# SAVE INCOMING MESSAGE
# ====================================

def save_incoming_message(

    sender_phone,

    message_text,

    user_id,

    is_read=0
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(

        """
        INSERT INTO inbox_messages(

            sender_phone,

            message_text,

            is_read,

            user_id

        )

        VALUES (?, ?, ?, ?)
        """,

        (
            sender_phone,

            message_text,

            is_read,

            user_id
        )
    )

    conn.commit()

    conn.close()

# =========================
# GET INBOX MESSAGES
# =========================

def get_inbox_messages(user_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT *

        FROM inbox_messages

        WHERE user_id = ?

        ORDER BY id DESC
        """,
        (user_id,)
    )

    messages = cursor.fetchall()

    updated_messages = []

    for msg in messages:

        msg = dict(msg)

        remaining_time = "Expired"

        try:

            cursor.execute(
                """
                SELECT last_reply_time

                FROM contacts

                WHERE phone ?

                LIMIT 1
                """,
                (
                    normalize_phone(
                        msg["sender_phone"]
                    ),
                )
            )

            contact = cursor.fetchone()

            if (
                contact
                and contact["last_reply_time"]
            ):

                reply_time = (
                    datetime.fromisoformat(
                        contact["last_reply_time"]
                    )
                )

                expiry_time = (
                    reply_time
                    + timedelta(hours=24)
                )

                now = datetime.now()

                if now < expiry_time:

                    remaining = (
                        expiry_time - now
                    )

                    total_seconds = int(
                        remaining.total_seconds()
                    )

                    hours = (
                        total_seconds // 3600
                    )

                    minutes = (
                        (
                            total_seconds % 3600
                        ) // 60
                    )

                    remaining_time = (
                        f"{hours}h {minutes}m"
                    )

        except Exception as e:

            print(
                "24h window error:",
                e
            )

        msg["window_remaining"] = (
            remaining_time
        )

        updated_messages.append(msg)

    conn.close()

    return updated_messages

# =========================
# INBOX COUNT
# =========================

def get_inbox_count(user_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT COUNT(*) as total

        FROM inbox_messages

        WHERE user_id = ?
        """,
        (user_id,)
    )

    total = cursor.fetchone()["total"]

    conn.close()

    return total
# ====================================
# GET CONVERSATIONS
# ====================================

def get_conversations(user_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(

        """
        SELECT

            inbox_messages.sender_phone,

            MAX(inbox_messages.created_at)
            as latest_time,

            (
                SELECT message_text

                FROM inbox_messages im2

                WHERE im2.sender_phone =
                      inbox_messages.sender_phone

                ORDER BY id DESC

                LIMIT 1
            ) as last_message,

            COUNT(*) as total_messages,

            contacts.name as contact_name

        FROM inbox_messages

        LEFT JOIN contacts

        ON contacts.phone =
           inbox_messages.sender_phone

        WHERE inbox_messages.user_id = ?

        GROUP BY inbox_messages.sender_phone

        ORDER BY latest_time DESC
        """,

        (user_id,)
    )

    conversations = cursor.fetchall()

    conn.close()

    return conversations
# ====================================
# GET CHAT MESSAGES
# ====================================

def get_chat_messages(

    sender_phone,

    user_id
):

    conn = get_connection()

    cursor = conn.cursor()

    # =========================
    # GET ALL CHAT MESSAGES
    # =========================

    cursor.execute(

        """
        SELECT *

        FROM inbox_messages

        WHERE sender_phone = ?
        AND user_id = ?

        ORDER BY id ASC
        """,

        (
            sender_phone,

            user_id
        )
    )

    messages = cursor.fetchall()

    updated_messages = []

    for message in messages:

        msg = dict(message)

        # =========================
        # AGENT MESSAGE STATUS
        # =========================

        if "Agent:" in msg["message_text"]:

            cursor.execute(

                """
                SELECT status

                FROM message_logs

                    WHERE phone = ?

                ORDER BY id DESC

                LIMIT 1
                """,

                (
                    normalize_phone(sender_phone),
                )
            )

            latest_log = cursor.fetchone()

            if latest_log:

                msg["message_status"] = (
                    latest_log["status"]
                )

            else:

                msg["message_status"] = (
                    "sent"
                )

        else:

            msg["message_status"] = ""

        updated_messages.append(msg)

    conn.close()

    return updated_messages
# ====================================
# GET UNREAD COUNT
# ====================================

def get_unread_count(

    sender_phone,

    user_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(

        """
        SELECT COUNT(*) as total

        FROM inbox_messages

        WHERE sender_phone = ?
        AND user_id = ?
        AND is_read = 0
        """,

        (
            sender_phone,

            user_id
        )
    )

    total = cursor.fetchone()["total"]

    conn.close()

    return total
# ====================================
# MARK CHAT AS READ
# ====================================

def mark_chat_as_read(

    sender_phone,

    user_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(

        """
        UPDATE inbox_messages

        SET is_read = 1

        WHERE sender_phone = ?
        AND user_id = ?
        """,

        (
            sender_phone,

            user_id
        )
    )

    conn.commit()

    conn.close()