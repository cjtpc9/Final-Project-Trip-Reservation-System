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


def initialize_database():
    seat_index.create(db.engine, checkfirst=True)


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


def add_reservation(passenger_name, row, column, ticket_number):
    if get_reservation_for_seat(row, column) is not None:
        raise ValueError("That seat is already reserved.")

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