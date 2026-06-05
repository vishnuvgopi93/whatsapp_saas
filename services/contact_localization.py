COUNTRY_PHONE_RULES = {

    "91": {
        "country": "India",
        "timezone": "Asia/Kolkata",
        "currency": "INR",
        "language": "English"
    },

    "1": {
        "country": "United States",
        "timezone": "America/New_York",
        "currency": "USD",
        "language": "English"
    },

    "44": {
        "country": "United Kingdom",
        "timezone": "Europe/London",
        "currency": "GBP",
        "language": "English"
    },

    "971": {
        "country": "United Arab Emirates",
        "timezone": "Asia/Dubai",
        "currency": "AED",
        "language": "Arabic"
    },

    "966": {
        "country": "Saudi Arabia",
        "timezone": "Asia/Riyadh",
        "currency": "SAR",
        "language": "Arabic"
    },

    "974": {
        "country": "Qatar",
        "timezone": "Asia/Qatar",
        "currency": "QAR",
        "language": "Arabic"
    },

    "965": {
        "country": "Kuwait",
        "timezone": "Asia/Kuwait",
        "currency": "KWD",
        "language": "Arabic"
    },

    "968": {
        "country": "Oman",
        "timezone": "Asia/Muscat",
        "currency": "OMR",
        "language": "Arabic"
    },

    "973": {
        "country": "Bahrain",
        "timezone": "Asia/Bahrain",
        "currency": "BHD",
        "language": "Arabic"
    },

    "92": {
        "country": "Pakistan",
        "timezone": "Asia/Karachi",
        "currency": "PKR",
        "language": "Urdu"
    },

    "880": {
        "country": "Bangladesh",
        "timezone": "Asia/Dhaka",
        "currency": "BDT",
        "language": "Bengali"
    },

    "94": {
        "country": "Sri Lanka",
        "timezone": "Asia/Colombo",
        "currency": "LKR",
        "language": "Sinhala"
    },

    "86": {
        "country": "China",
        "timezone": "Asia/Shanghai",
        "currency": "CNY",
        "language": "Chinese"
    },

    "81": {
        "country": "Japan",
        "timezone": "Asia/Tokyo",
        "currency": "JPY",
        "language": "Japanese"
    },

    "82": {
        "country": "South Korea",
        "timezone": "Asia/Seoul",
        "currency": "KRW",
        "language": "Korean"
    },

    "65": {
        "country": "Singapore",
        "timezone": "Asia/Singapore",
        "currency": "SGD",
        "language": "English"
    },

    "60": {
        "country": "Malaysia",
        "timezone": "Asia/Kuala_Lumpur",
        "currency": "MYR",
        "language": "Malay"
    },

    "66": {
        "country": "Thailand",
        "timezone": "Asia/Bangkok",
        "currency": "THB",
        "language": "Thai"
    },

    "61": {
        "country": "Australia",
        "timezone": "Australia/Sydney",
        "currency": "AUD",
        "language": "English"
    },

    "64": {
        "country": "New Zealand",
        "timezone": "Pacific/Auckland",
        "currency": "NZD",
        "language": "English"
    },

    "49": {
        "country": "Germany",
        "timezone": "Europe/Berlin",
        "currency": "EUR",
        "language": "German"
    },

    "33": {
        "country": "France",
        "timezone": "Europe/Paris",
        "currency": "EUR",
        "language": "French"
    },

    "39": {
        "country": "Italy",
        "timezone": "Europe/Rome",
        "currency": "EUR",
        "language": "Italian"
    },

    "34": {
        "country": "Spain",
        "timezone": "Europe/Madrid",
        "currency": "EUR",
        "language": "Spanish"
    },

    "7": {
        "country": "Russia",
        "timezone": "Europe/Moscow",
        "currency": "RUB",
        "language": "Russian"
    },

    "55": {
        "country": "Brazil",
        "timezone": "America/Sao_Paulo",
        "currency": "BRL",
        "language": "Portuguese"
    },

    "52": {
        "country": "Mexico",
        "timezone": "America/Mexico_City",
        "currency": "MXN",
        "language": "Spanish"
    },

    "27": {
        "country": "South Africa",
        "timezone": "Africa/Johannesburg",
        "currency": "ZAR",
        "language": "English"
    }
}


def detect_contact_localization(phone):

    if not phone:
        return default_localization()

    phone = phone.strip()

    sorted_codes = sorted(
        COUNTRY_PHONE_RULES.keys(),
        key=len,
        reverse=True
    )

    for code in sorted_codes:

        if phone.startswith(code):

            data = COUNTRY_PHONE_RULES[code]

            return {
                "phone_country_code": code,
                "country": data["country"],
                "timezone": data["timezone"],
                "currency": data["currency"],
                "language": data["language"]
            }

    return default_localization()


def default_localization():

    return {
        "phone_country_code": None,
        "country": None,
        "timezone": None,
        "currency": None,
        "language": None
    }