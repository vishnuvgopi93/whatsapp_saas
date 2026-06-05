from db import get_connection
from services.phone_utils import (
    normalize_phone
)

# ====================================
# ADD MESSAGE LOG
# ====================================

def add_message_log(

    campaign_id,

    phone,

    template_name,

    status,

    user_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(

        """
        INSERT INTO message_logs(

            campaign_id,

            phone,

            template_name,

            status,

            reply_status,

            user_id

        )

        VALUES (?, ?, ?, ?, ?, ?)
        """,

        (
            campaign_id,

            phone,

            template_name,

            status,

            "no_reply",

            user_id
        )
    )

    conn.commit()

    conn.close()

# =========================
# GET MESSAGE LOGS
# =========================

def get_message_logs(user_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT * FROM message_logs
        WHERE user_id = ?
        ORDER BY id DESC
        """,
        (user_id,)
    )

    logs = cursor.fetchall()

    conn.close()
    return logs
# ====================================
# UPDATE MESSAGE STATUS
# ====================================

def update_message_status(

    phone,

    status
):

    conn = get_connection()

    cursor = conn.cursor()

    normalized_phone = normalize_phone(phone)

    # =========================
    # DEBUG
    # =========================

    print(

        "UPDATING STATUS:",

        normalized_phone,

        status
    )

    # =========================
    # GET LATEST LOG
    # =========================

    cursor.execute(

        """
        SELECT id

        FROM message_logs

        WHERE phone = ?

        ORDER BY id DESC

        LIMIT 1
        """,

        (
            normalized_phone,
        )
    )

    latest_log = cursor.fetchone()

    if latest_log:

        log_id = latest_log["id"]

        print(
            "FOUND LOG ID:",
            log_id
        )

        cursor.execute(

            """
            UPDATE message_logs

            SET status = ?

            WHERE id = ?
            """,

            (
                status,

                log_id
            )
        )

        conn.commit()

        print(
            "STATUS UPDATED SUCCESSFULLY"
        )

    else:

        print(
            "NO MATCHING LOG FOUND"
        )

    conn.close()

# ====================================
# MARK MESSAGE AS REPLIED
# ====================================

def mark_message_as_replied(

    phone
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(

        """
        UPDATE message_logs

        SET reply_status = 'replied'

        WHERE id = (

            SELECT id

            FROM message_logs

            WHERE phone = ?

            ORDER BY id DESC

            LIMIT 1
        )
        """,

        (
            normalize_phone(phone),
        )
    )

    conn.commit()

    conn.close()

# ====================================
# CAMPAIGN SENT COUNT
# ====================================

def get_campaign_sent_count(

    campaign_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(

        """
        SELECT COUNT(*) as total

        FROM message_logs

        WHERE campaign_id = ?
        """,

        (campaign_id,)
    )

    total = cursor.fetchone()["total"]

    conn.close()

    return total

# ====================================
# CAMPAIGN DELIVERED COUNT
# ====================================

def get_campaign_delivered_count(

    campaign_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(

        """
        SELECT COUNT(*) as total

        FROM message_logs

        WHERE campaign_id = ?
        AND status = 'delivered'
        """,

        (campaign_id,)
    )

    total = cursor.fetchone()["total"]

    conn.close()

    return total

# ====================================
# CAMPAIGN READ COUNT
# ====================================

def get_campaign_read_count(

    campaign_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(

        """
        SELECT COUNT(*) as total

        FROM message_logs

        WHERE campaign_id = ?
        AND status = 'read'
        """,

        (campaign_id,)
    )

    total = cursor.fetchone()["total"]

    conn.close()

    return total

# ====================================
# CAMPAIGN REPLY COUNT
# ====================================

def get_campaign_reply_count(

    campaign_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(

        """
        SELECT COUNT(*) as total

        FROM message_logs

        WHERE campaign_id = ?
        AND reply_status = 'replied'
        """,

        (campaign_id,)
    )

    total = cursor.fetchone()["total"]

    conn.close()

    return total

# ====================================
# CAMPAIGN FAILED COUNT
# ====================================

def get_campaign_failed_count(

    campaign_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(

        """
        SELECT COUNT(*) as total

        FROM message_logs

        WHERE campaign_id = ?
        AND status = 'failed'
        """,

        (campaign_id,)
    )

    total = cursor.fetchone()["total"]

    conn.close()

    return total


    