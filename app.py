from flask import (
    Flask,
    request,
    send_from_directory
)

import os

from dotenv import load_dotenv

from db import init_db

from extensions import socketio

from services.webhook_service import (
    process_webhook
)


from routes.home_routes import home_bp
from routes.auth_routes import auth_bp
from routes.contact_routes import contact_bp
from routes.template_routes import template_bp
from routes.campaign_routes import campaign_bp
from routes.inbox_routes import inbox_bp
from routes.dashboard_routes import dashboard_bp
# ====================================
# LOAD ENV
# ====================================

load_dotenv()


# ====================================
# FLASK APP
# ====================================

app = Flask(__name__)
socketio.init_app(app)

app.secret_key = os.getenv(
    "FLASK_SECRET_KEY",
    "dev-secret-key-123"
)



from routes.home_routes import home_bp
from routes.auth_routes import auth_bp
from routes.contact_routes import contact_bp
from routes.template_routes import template_bp
from routes.campaign_routes import campaign_bp
from routes.inbox_routes import inbox_bp
from routes.dashboard_routes import dashboard_bp


init_db()
#============================
#BLUEPRINT
#============================

app.register_blueprint(home_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(contact_bp)
app.register_blueprint(template_bp)
app.register_blueprint(campaign_bp)
app.register_blueprint(inbox_bp)
app.register_blueprint(dashboard_bp)


# ====================================
# WEBHOOK
# ====================================

@app.route(
    "/webhook",
    methods=["GET", "POST"]
)
def webhook():

    # ====================================
    # VERIFY WEBHOOK
    # ====================================

    if request.method == "GET":

        verify_token = "my_verify_token"

        mode = request.args.get(
            "hub.mode"
        )

        token = request.args.get(
            "hub.verify_token"
        )

        challenge = request.args.get(
            "hub.challenge"
        )

        if (
            mode == "subscribe"
            and token == verify_token
        ):

            return challenge, 200

        return (
            "Verification failed",
            403
        )

    # ====================================
    # RECEIVE WEBHOOK
    # ====================================

    if request.method == "POST":

        return process_webhook(
            request.json
        )


# ====================================
# SERVE UPLOADS
# ====================================

@app.route(
    "/uploads/<path:filename>"
)
def uploaded_file(filename):

    return send_from_directory(
        "uploads",
        filename
    )



# ====================================
# RUN APP
# ====================================

if __name__ == "__main__":

    socketio.run(

    app,

    debug=True
)