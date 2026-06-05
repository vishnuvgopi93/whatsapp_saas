from db import get_connection

# ====================================
# ADD CAMPAIGN
# ====================================

def add_campaign(

    campaign_name,

    template_name,

    category,

    total_sent,

    user_id,

    status="completed"
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(

        """
        INSERT INTO campaigns(

            name,

            template_name,

            category,

            total_sent,

            status,

            user_id

        )

        VALUES (?, ?, ?, ?, ?, ?)
        """,

        (
            campaign_name,

            template_name,

            category,

            total_sent,

            status,

            user_id
        )
    )

    conn.commit()

    campaign_id = (
        cursor.lastrowid
    )

    conn.close()

    return campaign_id

    # =========================
    # GET CAMPAIGN ID
    # =========================

    campaign_id = (
        cursor.lastrowid
    )

    conn.close()

    return campaign_id

# ====================================
# GET CAMPAIGNS
# ====================================

def get_campaigns(user_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(

        """
        SELECT *

        FROM campaigns

        WHERE user_id = ?

        ORDER BY id DESC
        """,

        (user_id,)
    )

    campaigns = cursor.fetchall()

    conn.close()

    return campaigns

# ====================================
# GET CAMPAIGN BY ID
# ====================================

def get_campaign_by_id(

    campaign_id,

    user_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(

        """
        SELECT *

        FROM campaigns

        WHERE id = ?
        AND user_id = ?
        """,

        (
            campaign_id,

            user_id
        )
    )

    campaign = cursor.fetchone()

    conn.close()

    return campaign

# ====================================
# DELETE CAMPAIGN
# ====================================

def delete_campaign(

    campaign_id,

    user_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(

        """
        DELETE FROM campaigns

        WHERE id = ?
        AND user_id = ?
        """,

        (
            campaign_id,

            user_id
        )
    )

    conn.commit()

    conn.close()

# ====================================
# CAMPAIGN COUNT
# ====================================

def get_campaign_count(user_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(

        """
        SELECT COUNT(*) as total

        FROM campaigns

        WHERE user_id = ?
        """,

        (user_id,)
    )

    total = cursor.fetchone()["total"]

    conn.close()

    return total