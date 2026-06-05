from flask import (
    Blueprint,
    render_template
)

from utils.decorators import (
    login_required
)

home_bp = Blueprint(
    "home",
    __name__
)

# ====================================
# HOME
# ====================================

@home_bp.route("/")
@login_required
def home():

    return render_template(
        "home.html"
    )