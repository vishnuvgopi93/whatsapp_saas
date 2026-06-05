from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    jsonify,
    flash,
    session
)

from utils.decorators import (
    login_required
)

from models.inbox import (

    save_incoming_message,
    get_conversations,
    get_chat_messages,
    get_unread_count,
    mark_chat_as_read
)

from models.contacts import (
    get_contact_by_phone
)

from services.whatsapp_api import (
    send_text_message
)

from services.message_logs import (
    add_message_log
)

from extensions import socketio

inbox_bp = Blueprint(
    "inbox",
    __name__
)

# ====================================
# CRM INBOX
# ====================================

@inbox_bp.route("/inbox")
@login_required
def inbox_page():

    conversations = get_conversations(
        session["user_id"]
    )

    active_phone = request.args.get(
        "phone"
    )

    messages = []

    contact = None

    if active_phone:

        messages = get_chat_messages(

            active_phone,

            session["user_id"]
        )

        mark_chat_as_read(

            active_phone,

            session["user_id"]
        )

        contact = get_contact_by_phone(

            active_phone,

            session["user_id"]
        )

    return render_template(

        "inbox.html",

        conversations=conversations,

        active_phone=active_phone,

        messages=messages,

        contact=contact,

        get_unread_count=
        get_unread_count
    )

# ====================================
# GET CHAT MESSAGES API
# ====================================

@inbox_bp.route(
    "/get-chat-messages/<phone>"
)
@login_required
def get_chat_messages_api(phone):

    messages = get_chat_messages(

        phone,

        session["user_id"]
    )

    return jsonify([

        {
            "message_text":
            msg["message_text"],

            "created_at":
            msg["created_at"],

            "message_status":
            msg["message_status"]
        }

        for msg in messages
    ])

# ====================================
# GET CONVERSATIONS API
# ====================================

@inbox_bp.route(
    "/get-conversations"
)
@login_required
def get_conversations_api():

    conversations = get_conversations(

        session["user_id"]
    )

    return jsonify([

        {
            "phone":
            convo["sender_phone"],

            "name":
            convo["contact_name"],

            "last_message":
            convo["last_message"],

            "unread":
            get_unread_count(

                convo["sender_phone"],

                session["user_id"]
            )
        }

        for convo in conversations
    ])

# ====================================
# SEND CHAT REPLY
# ====================================

@inbox_bp.route(
    "/send-chat-reply",
    methods=["POST"]
)
@login_required
def send_chat_reply():

    sender_phone = request.form.get(
        "sender_phone"
    )

    message = request.form.get(
        "message"
    )

    response = send_text_message(

        sender_phone,

        message
    )

    print(response)

    message_status = "sent"

    if isinstance(response, dict):

        if response.get("error"):

            message_status = "failed"

    # =========================
    # SAVE MESSAGE LOG
    # =========================

    add_message_log(

        None,

        sender_phone,

        "chat_reply",

        message_status,

        session["user_id"]
    )

    # =========================
    # SAVE INBOX
    # =========================

    save_incoming_message(

        sender_phone,

        f"Agent: {message}",

        session["user_id"],

        1
    )

    # =========================
    # REALTIME EVENT
    # =========================

    socketio.emit(

        "new_message",

        {
            "phone": sender_phone,

            "message": f"Agent: {message}"
        }
    )

    flash(
        "Reply sent"
    )

    return redirect(
        f"/inbox?phone={sender_phone}"
    )