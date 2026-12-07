import os
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from models import (
    db,
    initialize_database,
    get_reservations,
    get_admin,
    delete_reservation
)

from seating import (
    get_seating_chart,
    get_cost_matrix,
    calculate_total_sales
)

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "reservations.db")

app.config["SQLALCHEMY_DATABASE_URI"] = (
    "sqlite:///" + DATABASE_PATH
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.secret_key = os.environ.get("SECRET_KEY", "it4320-trip-dev-key")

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


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if session.get("admin"):
        return redirect(url_for("admin"))

    error = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            error = "Please enter a username and password."
        else:
            admin_user = get_admin(username)

            if admin_user is None or admin_user.password != password:
                error = "Invalid username or password."
            else:
                session["admin"] = admin_user.username
                return redirect(url_for("admin"))

    return render_template("admin_login.html", error=error)


@app.route("/admin")
def admin():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    current_reservations = get_reservations()

    return render_template(
        "admin.html",
        seating_chart=get_seating_chart(current_reservations),
        total_sales=calculate_total_sales(current_reservations),
        reservations=current_reservations
    )


@app.route("/admin/delete/<int:reservation_id>", methods=["POST"])
def admin_delete(reservation_id):
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    try:
        if delete_reservation(reservation_id):
            flash("Reservation deleted.")
        else:
            flash("That reservation was not found.")
    except Exception:
        flash("Could not delete the reservation. Try again.")

    return redirect(url_for("admin"))


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("index"))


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
