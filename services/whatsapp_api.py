import os
import requests

from dotenv import load_dotenv

load_dotenv()

ACCESS_TOKEN = os.getenv(
    "WHATSAPP_ACCESS_TOKEN"
)

PHONE_NUMBER_ID = os.getenv(
    "WHATSAPP_PHONE_NUMBER_ID"
)

URL = (
    f"https://graph.facebook.com/"
    f"v23.0/"
    f"{PHONE_NUMBER_ID}/messages"
)


def send_template_message(
    to_phone,
    template_name
):

    headers = {
        "Authorization":
            f"Bearer {ACCESS_TOKEN}",

        "Content-Type":
            "application/json"
    }

    data = {
        "messaging_product": "whatsapp",

        "to": to_phone,

        "type": "template",

        "template": {
            "name": template_name,

            "language": {
                "code": "en_US"
            }
        }
    }

    response = requests.post(
        URL,
        headers=headers,
        json=data
    )

    return response.json()
# ====================================
# SEND TEXT MESSAGE
# ====================================

def send_text_message(

    phone,

    message
):

    import requests
    import os

    url = (
        f"https://graph.facebook.com/v22.0/"
        f"{PHONE_NUMBER_ID}/messages"
    )

    headers = {

        "Authorization":
        f"Bearer {ACCESS_TOKEN}",

        "Content-Type":
        "application/json"
    }

    payload = {

        "messaging_product":
        "whatsapp",

        "to":
        phone,

        "type":
        "text",

        "text": {

            "body":
            message
        }
    }

    response = requests.post(

        url,

        headers=headers,

        json=payload
    )

    return response.json()