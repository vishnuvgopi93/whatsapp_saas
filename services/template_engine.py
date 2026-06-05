import re


# ====================================
# EXTRACT VARIABLES
# ====================================

def extract_variables(template_text):

    if not template_text:
        return []

    variables = re.findall(
        r"{{(.*?)}}",
        template_text
    )

    clean_variables = []

    for variable in variables:

        variable = variable.strip()

        if (
            variable
            and variable not in clean_variables
        ):

            clean_variables.append(variable)

    return clean_variables


# ====================================
# RENDER TEMPLATE
# ====================================

def render_template_variables(
    template_text,
    data
):

    if not template_text:
        return ""

    rendered_text = template_text

    variables = extract_variables(
        template_text
    )

    for variable in variables:

        value = data.get(
            variable,
            ""
        )

        placeholder = (
            "{{" + variable + "}}"
        )

        rendered_text = rendered_text.replace(
            placeholder,
            str(value)
        )

    return rendered_text


# ====================================
# BUILD CONTACT TEMPLATE DATA
# ====================================

def build_contact_template_data(contact):

    if not contact:
        return {}

    return {

        "name": contact.get(
            "name",
            ""
        ),

        "phone": contact.get(
            "phone",
            ""
        ),

        "email": contact.get(
            "email",
            ""
        ),

        "country": contact.get(
            "country",
            ""
        ),

        "currency": contact.get(
            "currency",
            ""
        ),

        "timezone": contact.get(
            "timezone",
            ""
        ),

        "source": contact.get(
            "source",
            ""
        ),
    }


# ====================================
# GET MISSING VARIABLES
# ====================================

def get_missing_variables(
    template_text,
    data
):

    missing_variables = []

    variables = extract_variables(
        template_text
    )

    for variable in variables:

        value = data.get(variable)

        if (
            value is None
            or value == ""
        ):

            missing_variables.append(
                variable
            )

    return missing_variables