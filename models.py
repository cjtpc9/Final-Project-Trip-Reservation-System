from itertools import zip_longest

from flask import current_app
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

db = SQLAlchemy()


class Reservation(db.Model):
    __tablename__ = "reservations"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    passengerName = db.Column(db.Text, nullable=False)
    seatRow = db.Column(db.Integer, nullable=False)
    seatColumn = db.Column(db.Integer, nullable=False)
    eTicketNumber = db.Column(db.Text, nullable=False)
    created = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.current_timestamp()
    )


class Admin(db.Model):
    __tablename__ = "admins"

    username = db.Column(db.Text, primary_key=True)
    password = db.Column(db.Text, nullable=False)


seat_index = db.Index(
    "unique_reservation_seat",
    Reservation.seatRow,
    Reservation.seatColumn,
    unique=True
)

ticket_index = db.Index(
    "unique_reservation_ticket_number",
    Reservation.eTicketNumber,
    unique=True
)


def initialize_database():
    # existing data from canvas can have duplicates, so dont crash on startup
    for index in (seat_index, ticket_index):
        try:
            index.create(db.engine, checkfirst=True)
        except SQLAlchemyError:
            current_app.logger.warning(
                "Skipped index %s because of existing duplicate data.",
                index.name
            )


def get_reservations():
    return db.session.scalars(
        db.select(Reservation).order_by(Reservation.id)
    ).all()


def get_reservation(reservation_id):
    return db.session.get(Reservation, reservation_id)


def get_admin(username):
    return db.session.get(Admin, username)


def get_reservation_for_seat(row, column):
    return db.session.scalar(
        db.select(Reservation).filter_by(
            seatRow=row,
            seatColumn=column
        )
    )


def get_reservation_by_ticket_number(ticket_number):
    return db.session.scalar(
        db.select(Reservation).filter_by(
            eTicketNumber=ticket_number
        )
    )


def _generate_confirmation_code(first_name):
    clean_name = "".join(
        character for character in first_name
        if character.isalpha()
    )

    if not clean_name:
        raise ValueError("A valid first name is required.")

    course = "INFOTC4320"

    base_code = "".join(
        name_character + course_character
        for name_character, course_character
        in zip_longest(clean_name, course, fillvalue="")
    )

    code = base_code
    suffix = 2

    while get_reservation_by_ticket_number(code) is not None:
        code = f"{base_code}-{suffix}"
        suffix += 1

    return code


def add_reservation(passenger_name, row, column, *, first_name=None):
    if get_reservation_for_seat(row, column) is not None:
        raise ValueError("That seat is already reserved.")

    if first_name is None:
        name_parts = passenger_name.split()

        if not name_parts:
            raise ValueError("A passenger name is required.")

        first_name = name_parts[0]

    while True:
        ticket_number = _generate_confirmation_code(first_name)

        reservation = Reservation(
            passengerName=passenger_name,
            seatRow=row,
            seatColumn=column,
            eTicketNumber=ticket_number
        )

        try:
            db.session.add(reservation)
            db.session.commit()
            return reservation

        except IntegrityError:
            db.session.rollback()

            if get_reservation_for_seat(row, column) is not None:
                raise ValueError("That seat is already reserved.")

            if get_reservation_by_ticket_number(ticket_number) is not None:
                continue

            raise

        except SQLAlchemyError:
            db.session.rollback()
            raise


def delete_reservation(reservation_id):
    try:
        result = db.session.execute(
            db.delete(Reservation).where(
                Reservation.id == reservation_id
            )
        )

        db.session.commit()
        return result.rowcount > 0

    except SQLAlchemyError:
        db.session.rollback()
        raise
