from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    flash,
    session
)

import os

from werkzeug.utils import secure_filename

from utils.decorators import (
    login_required
)

from services.templates_manager import (
    add_template,
    get_templates,
    get_template_by_id,
    delete_template
)

from models.contacts import (
    get_contacts,
    get_contact_by_id
)

from services.whatsapp_api import (
    send_template_message
)

from services.message_logs import (
    add_message_log
)
from services.template_engine import (
    extract_variables,
    render_template_variables,
    build_contact_template_data,
    get_missing_variables
)

template_bp = Blueprint(
    "templates",
    __name__
)

# ====================================
# TEMPLATES HOME
# ====================================

@template_bp.route("/templates")
@login_required
def templates_home():

    return render_template(
        "templates.html"
    )

# ====================================
# CREATE TEMPLATE PAGE
# ====================================

@template_bp.route("/create-template")
@login_required
def create_template_page():

    return render_template(
        "create_template.html"
    )

# ====================================
# TEMPLATE LIBRARY
# ====================================

@template_bp.route("/template-library")
@login_required
def template_library_page():

    return render_template(

        "template_library.html",

        templates=get_templates(
            session["user_id"]
        )
    )

# ====================================
# ADD TEMPLATE
# ====================================

@template_bp.route(
    "/add-template",
    methods=["POST"]
)
@login_required
def add_template_route():

    name = request.form.get(
        "name"
    )

    category = request.form.get(
        "category"
    )

    header_type = request.form.get(
        "header_type"
    )

    body_text = request.form.get(
        "body_text"
    )
    variables = extract_variables(
    body_text
    )

    print(variables)
    header_content = ""

    # =========================
    # TEXT HEADER
    # =========================

    if header_type == "text":

        header_content = request.form.get(
            "header_text"
        )

    # =========================
    # FILE HEADER
    # =========================

    elif header_type in [
        "image",
        "video",
        "document"
    ]:

        file = request.files.get(
            "header_file"
        )

        if file and file.filename != "":

            filename = secure_filename(
                file.filename
            )

            file_path = os.path.join(
                "uploads",
                filename
            )

            file.save(file_path)

            header_content = file_path

    # =========================
    # SAVE TEMPLATE
    # =========================

    add_template(

        name,

        category,

        header_type,

        header_content,

        body_text,

        session["user_id"]
    )

    flash(
        "Template added"
    )

    return redirect(
        "/template-library"
    )

# ====================================
# TEMPLATE SENDER
# ====================================

@template_bp.route("/template-sender")
@login_required
def send_page():

    return render_template(

        "template_sender.html",

        contacts=get_contacts(
            session["user_id"]
        ),

        templates=get_templates(
            session["user_id"]
        )
    )

# ====================================
# DELETE TEMPLATE
# ====================================

@template_bp.route(
    "/delete-template/<int:template_id>"
)
@login_required
def delete_template_route(template_id):

    delete_template(
        template_id,
        session["user_id"]
    )

    flash(
        "Template deleted"
    )

    return redirect(
        "/template-library"
    )

# ====================================
# SEND TEMPLATE
# ====================================

@template_bp.route(
    "/send-template",
    methods=["POST"]
)
@login_required
def send_template_route():

    contact_id = int(

        request.form.get(
            "contact_id"
        )
    )

    template_id = int(

        request.form.get(
            "template_id"
        )
    )

    contact = get_contact_by_id(

        contact_id,

        session["user_id"]
    )

    template = get_template_by_id(

        template_id,

        session["user_id"]
    )
    print("FORM DATA:")
    print(request.form)

    print("CONTACT ID:")
    print(request.form.get("contact_id"))
    print("CONTACT RESULT:")
    print(contact)

    # =========================
    # VALIDATION
    # =========================

    if not contact:

        flash(
            "Invalid contact selected"
        )

        return redirect(
            "/template-sender"
        )

    if not template:

        flash(
            "Invalid template selected"
        )

        return redirect(
            "/template-sender"
        )

    # =========================
    # NORMALIZE PHONE
    # =========================

    normalized_phone = (
        contact["phone"]
        .replace("+", "")
        .replace(" ", "")
        .replace("-", "")
    )

    # =========================
    # SEND TEMPLATE
    # =========================

    response = send_template_message(

        normalized_phone,

        template["name"]
    )

    print(response)

    # =========================
    # DETECT FAILURE
    # =========================

    message_status = "sent"

    if isinstance(response, dict):

        if response.get("error"):

            message_status = "failed"

    # =========================
    # SAVE MESSAGE LOG
    # =========================

    add_message_log(

        None,

        normalized_phone,

        template["name"],

        message_status,

        session["user_id"]
    )

    flash(
        f"Template message {message_status}"
    )

    return redirect(
        "/template-sender"
    )