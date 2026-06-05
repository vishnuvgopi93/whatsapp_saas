from flask import jsonify

from models.contacts import (

    update_last_reply_time,
    add_contact,
    get_contact_by_phone,
    update_consent_status
)

from models.inbox import (
    save_incoming_message
)

from services.message_logs import (

    update_message_status,
    mark_message_as_replied
)

from extensions import socketio

# ====================================
# PROCESS WEBHOOK
# ====================================

def process_webhook(data):

    print("WEBHOOK RECEIVED:")

    print(data)

    try:

        entry = data["entry"][0]

        changes = entry["changes"][0]

        value = changes["value"]

        messages = value.get("messages")

        statuses = value.get("statuses")

        # =========================
        # MESSAGE STATUS UPDATES
        # =========================

        if statuses:

            status_data = statuses[0]

            message_status = status_data.get(
                "status"
            )

            recipient_id = status_data.get(
                "recipient_id"
            )

            print(
                "STATUS UPDATE:",
                recipient_id,
                message_status
            )

            update_message_status(

                recipient_id,

                message_status
            )

        # =========================
        # INCOMING MESSAGES
        # =========================

        if messages:

            message = messages[0]

            sender_phone = message["from"]

            # =========================
            # AUTO SAVE ORGANIC CONTACT
            # =========================

            existing_contact = get_contact_by_phone(

                sender_phone,

                1
            )

            # =========================
            # NEW CONTACT
            # =========================

            if not existing_contact:

                add_contact(

                    name="WhatsApp User",

                    phone=sender_phone,

                    consent_status="opted_in",

                    user_id=1,

                    source="organic"
                )

                print(
                    "NEW ORGANIC CONTACT SAVED"
                )

            # =========================
            # UNKNOWN -> OPTED IN
            # =========================

            elif (
                existing_contact["consent_status"]
                == "unknown"
            ):

                update_consent_status(

                    sender_phone,

                    "opted_in"
                )

                print(
                    "CONTACT UPDATED TO OPTED IN"
                )

            # =========================
            # MESSAGE TEXT
            # =========================

            message_text = ""

            if (
                message.get("type")
                == "text"
            ):

                message_text = (
                    message["text"]["body"]
                )

            message_text_lower = (
                message_text
                .lower()
                .strip()
            )

            # =========================
            # OPT OUT
            # =========================

            opt_out_keywords = [
                "stop",
                "unsubscribe",
                "end",
                "opt out"
            ]

            if (
                message_text_lower
                in opt_out_keywords
            ):

                update_consent_status(

                    sender_phone,

                    "opted_out"
                )

            # =========================
            # OPT IN
            # =========================

            opt_in_keywords = [
                "start",
                "yes",
                "subscribe",
                "join"
            ]

            if (
                message_text_lower
                in opt_in_keywords
            ):

                update_consent_status(

                    sender_phone,

                    "opted_in"
                )

            # =========================
            # UPDATE 24H WINDOW
            # =========================

            from datetime import datetime

            update_last_reply_time(

                sender_phone,

                datetime.now().isoformat()
            )

            # =========================
            # SAVE INBOX MESSAGE
            # =========================

            save_incoming_message(

                sender_phone,

                message_text,

                1
            )

            # =========================
            # REALTIME EVENT
            # =========================

            socketio.emit(

                "new_message",

                {
                    "phone": sender_phone,

                    "message": message_text
                }
            )

            # =========================
            # MARK REPLIED
            # =========================

            mark_message_as_replied(

                sender_phone
            )

    except Exception as e:

        print(
            "Webhook Error:",
            e
        )

    return jsonify({
        "status": "received"
    }), 200