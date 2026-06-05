from flask import (
    Blueprint,
    render_template,
    session
)

from utils.decorators import (
    login_required
)

from models.contacts import (
    get_contacts,
    get_total_contacts
)

from models.campaigns import (
    get_campaigns,
    get_campaign_count
)

from models.inbox import (
    get_inbox_count
)

from services.message_logs import (

    get_message_logs,

    get_campaign_sent_count,
    get_campaign_delivered_count,
    get_campaign_read_count,
    get_campaign_reply_count,
    get_campaign_failed_count
)

dashboard_bp = Blueprint(
    "dashboard",
    __name__
)

# ====================================
# MESSAGE LOGS
# ====================================

@dashboard_bp.route("/message-logs")
@login_required
def message_logs_page():

    return render_template(

        "message_logs.html",

        logs=get_message_logs(
            session["user_id"]
        )
    )

# ====================================
# DASHBOARD
# ====================================

@dashboard_bp.route("/dashboard")
@login_required
def dashboard():

    contacts = get_contacts(
        session["user_id"]
    )

    campaigns = get_campaigns(
        session["user_id"]
    )

    # =========================
    # CONTACT COUNTS
    # =========================

    opted_in_count = len(

        [
            c for c in contacts

            if c["consent_status"]
            == "opted_in"
        ]
    )

    opted_out_count = len(

        [
            c for c in contacts

            if c["consent_status"]
            == "opted_out"
        ]
    )

    organic_count = len(

        [
            c for c in contacts

            if c["source"]
            == "organic"
        ]
    )

    return render_template(

        "dashboard.html",

        contacts=contacts,

        campaigns=campaigns,

        total_contacts=
        get_total_contacts(
            session["user_id"]
        ),

        campaign_count=
        get_campaign_count(
            session["user_id"]
        ),

        inbox_count=
        get_inbox_count(
            session["user_id"]
        ),

        opted_in_count=
        opted_in_count,

        opted_out_count=
        opted_out_count,

        organic_count=
        organic_count,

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