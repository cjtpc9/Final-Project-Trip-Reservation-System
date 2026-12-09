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
    delete_reservation,
    add_reservation
)

from seating import (
    get_seating_chart,
    get_cost_matrix,
    calculate_total_sales
)

from sqlalchemy.exc import SQLAlchemyError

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


@app.route("/reservations", methods=["GET", "POST"])
def reservations():
    errors = []

    if request.method == "POST":
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        row = request.form.get("seat_row", "")
        column = request.form.get("seat_column", "")

        for name, label in [
            (first_name, "First name"),
            (last_name, "Last name")
        ]:
            if not name:
                errors.append(label + " is required.")

            elif len(name) > 50 or not any(
                c.isalpha() for c in name
            ) or not all(
                c.isalpha() or c in " -'’" for c in name
            ):
                errors.append(
                    label + " must contain valid letters "
                    "and be at most 50 characters."
                )

        if row not in [str(i) for i in range(1, 13)]:
            errors.append("Select a seat row from 1 to 12.")

        if column not in [str(i) for i in range(1, 5)]:
            errors.append("Select a seat column from 1 to 4.")

        if not errors:
            try:
                reservation = add_reservation(
                    first_name + " " + last_name,
                    int(row) - 1,
                    int(column) - 1,
                    first_name=first_name
                )

            except ValueError as exc:
                errors.append(str(exc))

            except SQLAlchemyError:
                app.logger.exception(
                    "Reservation could not be saved."
                )
                errors.append(
                    "Could not save the reservation. Please try again."
                )

            else:
                flash(
                    "Reservation confirmed! Your reservation code is "
                    + reservation.eTicketNumber
                )
                return redirect(url_for("reservations"))

    current_reservations = get_reservations()

    return render_template(
        "reservations.html",
        errors=errors,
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