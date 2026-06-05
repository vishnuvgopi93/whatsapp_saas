def normalize_phone(phone):

    if not phone:
        return ""

    phone = str(phone)

    phone = (
        phone.replace("+", "")
        .replace(" ", "")
        .replace("-", "")
        .replace("(", "")
        .replace(")", "")
        .replace(".0", "")
    )

    phone = "".join(

        c for c in phone

        if c.isdigit()
    )

    # REMOVE LEADING ZERO

    if phone.startswith("0"):

        phone = phone[1:]

    return phone