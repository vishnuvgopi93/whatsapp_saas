from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    flash,
    session
)

import time

from utils.decorators import (
    login_required
)

from services.templates_manager import (
    get_templates,
    get_template_by_id
)

from models.contacts import (
    get_contacts
)

from models.campaigns import (
    add_campaign,
    get_campaigns
)

from services.whatsapp_api import (
    send_template_message
)

from services.message_logs import (

    get_campaign_sent_count,
    get_campaign_delivered_count,
    get_campaign_read_count,
    get_campaign_reply_count,
    get_campaign_failed_count,
    add_message_log
)
from services.template_engine import (
    render_template_variables,
    build_contact_template_data
)
from db import get_connection
from services.phone_utils import (
    normalize_phone
)

campaign_bp = Blueprint(
    "campaigns",
    __name__
)

# ====================================
# CAMPAIGNS PAGE
# ====================================

@campaign_bp.route("/campaigns")
@login_required
def campaigns_page():

    return render_template(

        "campaigns.html",

        templates=get_templates(
            session["user_id"]
        ),

        campaigns=get_campaigns(
            session["user_id"]
        ),

        get_campaign_sent_count=
        get_campaign_sent_count,

        get_campaign_delivered_count=
        get_campaign_delivered_count,

        get_campaign_read_count=
        get_campaign_read_count,

        get_campaign_reply_count=
        get_campaign_reply_count,

        get_campaign_failed_count=
        get_campaign_failed_count
    )

# ====================================
# START CAMPAIGN
# ====================================

@campaign_bp.route(
    "/start-campaign",
    methods=["POST"]
)
@login_required
def start_campaign():

    campaign_name = request.form.get(
        "campaign_name"
    )

    template = get_template_by_id(

        request.form.get(
            "template_id"
        ),

        session["user_id"]
    )

    contacts = get_contacts(
        session["user_id"]
    )

    total_sent = 0

    sent_numbers = set()

    # =========================
    # CREATE CAMPAIGN
    # =========================

    campaign_id = add_campaign(

        campaign_name,

        template["name"],
        template["category"],
        0,

        session["user_id"]
    )

    # =========================
    # SEND TO CONTACTS
    # =========================

    for contact in contacts:

        normalized_phone = normalize_phone(
            contact["phone"]
        )

        if normalized_phone in sent_numbers:

            print(
                "Duplicate skipped:",
                normalized_phone
            )

            continue

        sent_numbers.add(
            normalized_phone
        )

        # =========================
        # ONLY OPTED IN
        # =========================

        if (
            contact["consent_status"]
            != "opted_in"
        ):

            continue

        # =========================
        # SEND TEMPLATE
        # =========================

        response = send_template_message(

            normalized_phone,

            template["name"]
        )

        print(response)

        message_status = "sent"

        if isinstance(response, dict):

            if response.get("error"):

                message_status = "failed"

        # =========================
        # SAVE LOG
        # =========================

        add_message_log(

            campaign_id,

            normalized_phone,

            template["name"],

            message_status,

            session["user_id"]
        )

        if message_status == "sent":

            total_sent += 1

        time.sleep(3)

    # =========================
    # UPDATE TOTAL SENT
    # =========================

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(

        """
        UPDATE campaigns

        SET total_sent = ?

        WHERE id = ?
        """,

        (
            total_sent,

            campaign_id
        )
    )

    conn.commit()

    conn.close()

    flash(
        f"Campaign completed. {total_sent} messages sent."
    )

    return redirect(
        "/campaigns"
    )