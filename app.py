import os
from flask import Flask, render_template, request, redirect, url_for

from models import (
    db,
    initialize_database,
    get_reservations
)

from seating import (
    get_seating_chart,
    get_cost_matrix
)

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "reservations.db")

app.config["SQLALCHEMY_DATABASE_URI"] = (
    "sqlite:///" + DATABASE_PATH
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


@app.route("/", methods=["GET", "POST"])
def index():
    error = None

    if request.method == "POST":
        option = request.form.get("option")

        if option == "reserve":
            return redirect(url_for("reservations"))

        elif option == "admin":
            return redirect(url_for("admin_login"))

        else:
            error = "Please select a valid option."

    return render_template("index.html", error=error)


@app.route("/reservations")
def reservations():
    current_reservations = get_reservations()

    return render_template(
        "message.html",
        title="Reserve Your Seat",
        message="Reservation form under development.",
        seating_chart=get_seating_chart(current_reservations),
        cost_matrix=get_cost_matrix()
    )


@app.route("/admin/login")
def admin_login():
    return render_template(
        "message.html",
        title="Admin Login",
        message="Administrator login page under development."
    )


@app.errorhandler(404)
def page_not_found(error):
    return render_template(
        "message.html",
        title="Page Not Found",
        message="The requested page does not exist."
    ), 404


if __name__ == "__main__":
    if not os.path.isfile(DATABASE_PATH):
        raise FileNotFoundError(
            "Copy reservations.db from Canvas into the project folder."
        )

    with app.app_context():
        initialize_database()

    app.run(host="0.0.0.0", port=5000, debug=True)