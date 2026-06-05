from db import get_connection
import csv

from services.contact_localization import (
    detect_contact_localization
)

from services.phone_utils import (
    normalize_phone
)

# =========================
# ADD CONTACT
# =========================

def add_contact(
    name,
    phone,
    email,
    consent_status,
    user_id,
    source="manual"
):

    conn = get_connection()

    cursor = conn.cursor()

    # =========================
    # VALIDATE COUNTRY CODE
    # =========================

    phone = str(phone).strip()

    allowed_chars = "+0123456789"

    if any(char not in allowed_chars for char in phone):

        conn.close()

        return "invalid_number"


    if  not phone.startswith("+"):

        conn.close()

        return "missing_country_code"

    # =========================
    # NORMALIZE PHONE
    # =========================

    phone = normalize_phone(phone)

    # =========================
    # CHECK DUPLICATE
    # =========================

    cursor.execute(
        """
        SELECT *
        FROM contacts

        WHERE phone = ?
        AND user_id = ?
        """,
        (
            phone,
            user_id
        )
    )

    existing_contact = cursor.fetchone()

    if existing_contact:

        conn.close()

        return "duplicate"

    # =========================
    # LOCALIZATION
    # =========================

    localization = detect_contact_localization(
        phone
    )

    country = localization["country"]

    timezone = localization["timezone"]

    currency = localization["currency"]

    language = localization["language"]

    phone_country_code = localization[
        "phone_country_code"
    ]

    # =========================
    # INSERT CONTACT
    # =========================

    cursor.execute(
        """
        INSERT INTO contacts(

            name,
            phone,
            email,
            consent_status,
            source,
            consent_updated_at,
            user_id,
            country,
            timezone,
            currency,
            language,
            phone_country_code

        )

        VALUES (?, ?, ?, ?, ?, datetime('now'), ?, ?, ?, ?, ?, ?)
        """,
        (
            name,
            phone,
            email,
            consent_status,
            source,
            user_id,
            country,
            timezone,
            currency,
            language,
            phone_country_code
        )
    )

    conn.commit()

    conn.close()

    return "success"

# =========================
# GET CONTACTS
# =========================

def get_contacts(user_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT *
        FROM contacts

        WHERE user_id = ?
        """,
        (user_id,)
    )

    contacts = cursor.fetchall()

    conn.close()

    return contacts

# =========================
# GET CONTACT BY ID
# =========================

def get_contact_by_id(
    contact_id,
    user_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT *

        FROM contacts

        WHERE id = ?
        AND user_id = ?
        """,
        (
            contact_id,
            user_id
        )
    )

    contact = cursor.fetchone()

    conn.close()

    return contact

# =========================
# GET CONTACT BY PHONE
# =========================

def get_contact_by_phone(
    phone,
    user_id
):

    conn = get_connection()

    cursor = conn.cursor()

    normalized_phone = normalize_phone(phone)

    cursor.execute(
        """
        SELECT *

        FROM contacts

        WHERE phone = ?
        AND user_id = ?
        """,
        (
            normalized_phone,
            user_id
        )
    )

    contact = cursor.fetchone()

    conn.close()

    return contact

# =========================
# FILTER CONTACTS
# =========================

def get_filtered_contacts(
    user_id,
    consent_status=None
):

    conn = get_connection()

    cursor = conn.cursor()

    if (
        consent_status
        and consent_status != "all"
    ):

        cursor.execute(
            """
            SELECT *

            FROM contacts

            WHERE user_id = ?
            AND consent_status = ?
            """,
            (
                user_id,
                consent_status
            )
        )

    else:

        cursor.execute(
            """
            SELECT *

            FROM contacts

            WHERE user_id = ?
            """,
            (user_id,)
        )

    contacts = cursor.fetchall()

    conn.close()

    return contacts

# =========================
# DELETE CONTACT
# =========================

def delete_contact(
    contact_id,
    user_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM contacts

        WHERE id = ?
        AND user_id = ?
        """,
        (
            contact_id,
            user_id
        )
    )

    conn.commit()

    conn.close()

# =========================
# IMPORT CSV
# =========================

def import_contacts_from_csv(
    file,
    user_id
):

    conn = get_connection()

    cursor = conn.cursor()

    decoded = file.stream.read().decode(
        "utf-8"
    ).splitlines()

    reader = csv.DictReader(decoded)

    reader.fieldnames = [
        field.strip().lower().replace(
            "\ufeff",
            ""
        )
        for field in reader.fieldnames
    ]

    imported = 0

    duplicate_skipped = 0

    missing_country_code_skipped = 0

    invalid_number_skipped = 0

    excel_warning = False

    seen_numbers = set()

    for row in reader:

        clean_row = {
            key.strip().lower(): (
                value.strip()
                if value else ""
            )
            for key, value in row.items()
        }

        # =========================
        # NAME
        # =========================

        name = clean_row.get(
            "name",
            ""
        )

        # =========================
        # PHONE
        # =========================

        phone = clean_row.get(
            "phone",
            ""
        )

        phone = str(phone).strip()

        allowed_chars = "+0123456789"

        if any(char not in allowed_chars for char in phone):

            invalid_number_skipped += 1
            continue

        # =========================
        # CHECK COUNTRY CODE
        # =========================

        if not phone.startswith("+"):

            missing_country_code_skipped += 1

            continue

        # =========================
        # INVALID START CHECK
        # =========================

        if phone.startswith("+0"):

            invalid_number_skipped += 1

            continue

        # =========================
        # EXCEL DAMAGE CHECK
        # =========================

        if "e+" in phone.lower():

            excel_warning = True

            invalid_number_skipped += 1

            continue

        # =========================
        # NORMALIZE PHONE
        # =========================

        phone = normalize_phone(phone)

        # =========================
        # VALIDATE PHONE
        # =========================

        if not phone:

            invalid_number_skipped += 1

            continue

        if len(phone) < 10:

            invalid_number_skipped += 1

            continue

        # =========================
        # EMAIL
        # =========================

        email = clean_row.get(
            "email",
            ""
        )

        # =========================
        # LOCALIZATION
        # =========================

        localization = detect_contact_localization(
            phone
        )

        country = localization["country"]

        timezone = localization["timezone"]

        currency = localization["currency"]

        language = localization["language"]

        phone_country_code = localization[
            "phone_country_code"
        ]

        # =========================
        # CONSENT STATUS
        # =========================

        consent_status = clean_row.get(
            "consent_status",
            "unknown"
        )

        if not consent_status:

            consent_status = "unknown"

        consent_status = consent_status.lower()

        if consent_status in [
            "yes",
            "y",
            "true"
        ]:

            consent_status = "opted_in"

        elif consent_status in [
            "no",
            "n",
            "false"
        ]:

            consent_status = "opted_out"

        elif consent_status not in [
            "opted_in",
            "opted_out",
            "unknown"
        ]:

            consent_status = "unknown"

        # =========================
        # CSV DUPLICATE CHECK
        # =========================

        if phone in seen_numbers:

            duplicate_skipped += 1

            continue

        seen_numbers.add(phone)

        # =========================
        # DB DUPLICATE CHECK
        # =========================

        cursor.execute(
            """
            SELECT id

            FROM contacts

            WHERE phone = ?
            AND user_id = ?
            """,
            (
                phone,
                user_id
            )
        )

        existing = cursor.fetchone()

        if existing:

            duplicate_skipped += 1

            continue

        # =========================
        # INSERT CONTACT
        # =========================

        try:

            cursor.execute(
                """
                INSERT INTO contacts(

                    name,
                    phone,
                    email,
                    consent_status,
                    source,
                    consent_updated_at,
                    user_id,
                    country,
                    timezone,
                    currency,
                    language,
                    phone_country_code

                )

                VALUES (
                    ?, ?, ?, ?, ?,
                    datetime('now'),
                    ?, ?, ?, ?, ?, ?
                )
                """,
                (
                    name,
                    phone,
                    email,
                    consent_status,
                    "csv",
                    user_id,
                    country,
                    timezone,
                    currency,
                    language,
                    phone_country_code
                )
            )

            imported += 1

        except Exception as e:

            print("SKIPPED:", e)

            invalid_number_skipped += 1

    conn.commit()

    conn.close()

    return (
        imported,
        duplicate_skipped,
        missing_country_code_skipped,
        invalid_number_skipped
    ) 
    
    

# =========================
# UPDATE CONSENT
# =========================

def update_consent_status(
    phone,
    consent_status
):

    conn = get_connection()

    cursor = conn.cursor()

    normalized_phone = normalize_phone(phone)

    cursor.execute(
        """
        UPDATE contacts

        SET
            consent_status = ?,
            consent_updated_at = datetime('now')

        WHERE phone = ?
        """,
        (
            consent_status,
            normalized_phone
        )
    )

    conn.commit()

    conn.close()

# =========================
# UPDATE LAST REPLY TIME
# =========================

def update_last_reply_time(
    phone,
    reply_time
):

    conn = get_connection()

    cursor = conn.cursor()

    normalized_phone = normalize_phone(phone)

    cursor.execute(
        """
        UPDATE contacts

        SET last_reply_time = ?

        WHERE phone = ?
        """,
        (
            reply_time,
            normalized_phone
        )
    )

    conn.commit()

    conn.close()

# =========================
# TOTAL CONTACTS
# =========================

def get_total_contacts(user_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT COUNT(*) as total

        FROM contacts

        WHERE user_id = ?
        """,
        (user_id,)
    )

    total = cursor.fetchone()["total"]

    conn.close()

    return total

# =========================
# ORGANIC CONTACT COUNT
# =========================

def get_organic_contact_count(user_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT COUNT(*) as total

        FROM contacts

        WHERE source = 'organic'
        AND user_id = ?
        """,
        (user_id,)
    )

    total = cursor.fetchone()["total"]

    conn.close()

    return total

# =========================
# OPTED IN COUNT
# =========================

def get_opted_in_count(user_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT COUNT(*) as total

        FROM contacts

        WHERE consent_status = 'opted_in'
        AND user_id = ?
        """,
        (user_id,)
    )

    total = cursor.fetchone()["total"]

    conn.close()

    return total

# =========================
# OPTED OUT COUNT
# =========================

def get_opted_out_count(user_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT COUNT(*) as total

        FROM contacts

        WHERE consent_status = 'opted_out'
        AND user_id = ?
        """,
        (user_id,)
    )

    total = cursor.fetchone()["total"]

    conn.close()

    return total