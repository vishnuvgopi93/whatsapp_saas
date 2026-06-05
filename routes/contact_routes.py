from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    flash,
    session
)

from models.contacts import (

    add_contact,
    get_contacts,
    import_contacts_from_csv,
    delete_contact
)

from utils.decorators import (
    login_required
)

contact_bp = Blueprint(
    "contacts",
    __name__
)

# ====================================
# CONTACTS PAGE
# ====================================

@contact_bp.route("/contacts")
@login_required
def contacts_page():

    contacts = get_contacts(
        session["user_id"]
    )

    total_contacts = len(contacts)

    active_contacts = len([

        c for c in contacts

        if str(
            c["consent_status"]
        ).lower().replace(" ","_")

        == "opted_in"
    ])

    blocked_contacts = len([

        c for c in contacts

        if str(
            c["consent_status"]
        ).lower().replace(" ","_")

        == "opted_out"
    ])

    return render_template(

        "contacts.html",

        contacts=contacts,

        total_contacts=total_contacts,

        active_contacts=active_contacts,

        blocked_contacts=blocked_contacts
    )

# ====================================
# ADD CONTACT
# ====================================

@contact_bp.route(
    "/add-contact",
    methods=["POST"]
)
@login_required
def add_contact_route():

    result = add_contact(

        request.form.get("name"),

        request.form.get("phone"),

        request.form.get("email"),

        request.form.get(
            "consent_status"
        ),

        session["user_id"]
    )

    # =========================
    # DUPLICATE
    # =========================

    if result == "duplicate":

        flash(
            "Contact already exists",
            "warning"
        )

        return redirect(
            "/contacts"
        )

    # =========================
    # MISSING COUNTRY CODE
    # =========================

    elif result == "missing_country_code":

        flash(
            "Phone number must include country code",
            "warning"
        )

        return redirect(
            "/contacts"
        )

    # =========================
    # INVALID NUMBER
    # =========================

    elif result == "invalid_number":

        flash(
            "Invalid phone number",
            "warning"
        )

        return redirect(
            "/contacts"
        )

    # =========================
    # SUCCESS
    # =========================

    flash(
        "Contact added successfully",
        "success"
    )

    return redirect(
        "/contacts"
    )
# ====================================
# IMPORT CSV
# ====================================

@contact_bp.route(
    "/import-csv",
    methods=["POST"]
)
@login_required
def import_csv():

    file = request.files.get(
        "csv_file"
    )

    if not file:

        flash(
            "Please select a CSV file",
            "warning"
        )

        return redirect(
            "/contacts"
        )

    (
        imported,
        duplicate_skipped,
        missing_country_code_skipped,
        invalid_number_skipped
    ) = import_contacts_from_csv(
        file,
        session["user_id"]
    )

    flash(
        f"""
        {imported} contacts imported successfully.

        {duplicate_skipped} duplicate numbers skipped.

        {missing_country_code_skipped} skipped due to missing country code.

        {invalid_number_skipped} invalid numbers skipped.
        """,
        "success"
    )

    return redirect(
        "/contacts"
    )

# ====================================
# DELETE CONTACT
# ====================================

@contact_bp.route(
    "/delete-contact/<int:contact_id>"
)
@login_required
def delete_contact_route(contact_id):

    delete_contact(
        contact_id,
        session["user_id"]
    )

    flash(
        "Contact deleted"
    )

    return redirect(
        "/contacts"
    )