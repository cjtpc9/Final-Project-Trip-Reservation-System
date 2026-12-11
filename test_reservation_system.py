import unittest
import sqlite3
import tempfile
import shutil
import runpy

from pathlib import Path
from contextlib import closing
from types import SimpleNamespace
from sqlalchemy import inspect

from models import (
    db,
    Admin,
    Reservation,
    initialize_database,
    get_reservations,
    get_reservation_for_seat,
    seat_index,
    ticket_index
)

from seating import (
    valid_seat,
    get_cost_matrix,
    get_seating_chart,
    calculate_total_sales
)

ROOT = Path(__file__).resolve().parent


class TestSeating(unittest.TestCase):

    def test_cost_matrix(self):
        matrix = get_cost_matrix()

        self.assertEqual(len(matrix), 12)
        self.assertEqual(
            matrix,
            [[100, 75, 50, 100] for _ in range(12)]
        )

    def test_valid_seats(self):
        self.assertTrue(valid_seat(0, 0))
        self.assertTrue(valid_seat(11, 3))
        self.assertFalse(valid_seat(-1, 0))
        self.assertFalse(valid_seat(12, 0))
        self.assertFalse(valid_seat(0, 4))
        self.assertFalse(valid_seat("1", "2"))

    def test_seating_chart(self):
        reservations = [
            SimpleNamespace(seatRow=0, seatColumn=1),
            SimpleNamespace(seatRow=11, seatColumn=3)
        ]

        chart = get_seating_chart(reservations)

        self.assertEqual(len(chart), 12)
        self.assertTrue(all(len(row) == 4 for row in chart))
        self.assertEqual(chart[0][1], "X")
        self.assertEqual(chart[11][3], "X")
        self.assertEqual(chart[0][0], "O")
        self.assertEqual(
            sum(row.count("O") for row in chart), 46
        )

    def test_total_sales(self):
        reservations = [
            SimpleNamespace(seatRow=0, seatColumn=0),
            SimpleNamespace(seatRow=1, seatColumn=1),
            SimpleNamespace(seatRow=2, seatColumn=2),
            SimpleNamespace(seatRow=3, seatColumn=3)
        ]

        self.assertEqual(
            calculate_total_sales(reservations), 325
        )
        self.assertEqual(calculate_total_sales([]), 0)


class TestReservationSystem(unittest.TestCase):

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)

        folder = Path(directory.name)

        shutil.copy2(ROOT / "app.py", folder / "app.py")
        shutil.copytree(
            ROOT / "templates",
            folder / "templates"
        )

        with closing(
            sqlite3.connect(folder / "reservations.db")
        ) as connection:
            connection.executescript(
                (ROOT / "schema.sql").read_text()
            )
            connection.commit()

        self.app = runpy.run_path(
            str(folder / "app.py"),
            run_name="trip_test_app"
        )["app"]

        self.app.config.update(
            TESTING=True,
            SECRET_KEY="test-only-key"
        )

        self.addCleanup(self.cleanup_database)
        self.client = self.app.test_client()

        with self.app.app_context():
            initialize_database()

            db.session.add(Admin(
                username="testadmin",
                password="testpassword"
            ))

            db.session.add(Reservation(
                passengerName="Existing Passenger",
                seatRow=0,
                seatColumn=1,
                eTicketNumber="EXISTING"
            ))

            db.session.commit()

    def cleanup_database(self):
        with self.app.app_context():
            db.session.remove()
            db.engine.dispose()

    def reserve(self, row="1", column="1"):
        return self.client.post(
            "/reservations",
            data={
                "first_name": "Alice",
                "last_name": "Test",
                "seat_row": row,
                "seat_column": column
            },
            follow_redirects=True
        )

    def login(self):
        return self.client.post(
            "/admin/login",
            data={
                "username": "testadmin",
                "password": "testpassword"
            },
            follow_redirects=True
        )

    def test_main_menu_and_navigation(self):
        self.assertEqual(
            self.client.get("/").status_code, 200
        )

        response = self.client.post("/", data={})
        self.assertIn(
            b"Please select a valid option", response.data
        )

        response = self.client.post(
            "/", data={"option": "reserve"}
        )
        self.assertTrue(
            response.location.endswith("/reservations")
        )

        response = self.client.post(
            "/", data={"option": "admin"}
        )
        self.assertTrue(
            response.location.endswith("/admin/login")
        )

        self.assertEqual(
            self.client.get("/invalid").status_code, 404
        )

    def test_reservation_validation(self):
        response = self.client.post(
            "/reservations", data={}
        )

        self.assertIn(
            b"First name is required", response.data
        )

        response = self.client.post(
            "/reservations",
            data={
                "first_name": "123",
                "last_name": "Test",
                "seat_row": "13",
                "seat_column": "5"
            }
        )

        self.assertIn(
            b"must contain valid letters", response.data
        )
        self.assertIn(
            b"Select a seat row", response.data
        )
        self.assertIn(
            b"Select a seat column", response.data
        )

        with self.app.app_context():
            self.assertEqual(len(get_reservations()), 1)

    def test_reservation_and_confirmation(self):
        response = self.reserve()

        self.assertIn(
            b"Reservation confirmed", response.data
        )
        self.assertIn(
            b"AIlNiFcOeTC4320", response.data
        )

        with self.app.app_context():
            reservation = get_reservation_for_seat(0, 0)

            self.assertIsNotNone(reservation)
            self.assertEqual(
                reservation.passengerName, "Alice Test"
            )
            self.assertEqual(
                reservation.eTicketNumber, "AIlNiFcOeTC4320"
            )
            self.assertEqual(len(get_reservations()), 2)

    def test_duplicate_seat_prevention(self):
        self.reserve()

        response = self.reserve()

        self.assertIn(
            b"That seat is already reserved", response.data
        )

        with self.app.app_context():
            self.assertEqual(len(get_reservations()), 2)

    def test_unique_confirmation_codes(self):
        self.reserve("1", "1")
        self.reserve("1", "3")

        with self.app.app_context():
            first = get_reservation_for_seat(0, 0)
            second = get_reservation_for_seat(0, 2)

            self.assertEqual(
                first.eTicketNumber, "AIlNiFcOeTC4320"
            )
            self.assertEqual(
                second.eTicketNumber, "AIlNiFcOeTC4320-2"
            )

    def test_admin_authentication(self):
        self.assertEqual(
            self.client.get("/admin").status_code, 302
        )

        self.assertEqual(
            self.client.post("/admin/delete/1").status_code,
            302
        )

        response = self.client.post(
            "/admin/login",
            data={
                "username": "incorrect",
                "password": "incorrect"
            }
        )

        self.assertIn(
            b"Invalid username or password", response.data
        )

        response = self.login()

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            b"Administrator Portal", response.data
        )

        self.client.get("/admin/logout")

        self.assertEqual(
            self.client.get("/admin").status_code, 302
        )

    def test_reservation_deletion_and_sales(self):
        self.reserve()

        with self.app.app_context():
            reservation = get_reservation_for_seat(0, 0)
            reservation_id = reservation.id

        response = self.login()

        self.assertIn(b"$175.00", response.data)
        self.assertIn(b"Alice Test", response.data)

        response = self.client.post(
            f"/admin/delete/{reservation_id}",
            follow_redirects=True
        )

        self.assertIn(
            b"Reservation deleted", response.data
        )
        self.assertIn(b"$75.00", response.data)
        self.assertEqual(
            self.client.get("/admin").status_code, 200
        )

        with self.app.app_context():
            reservations = get_reservations()

            self.assertEqual(len(reservations), 1)
            self.assertEqual(
                calculate_total_sales(reservations), 75
            )
            self.assertEqual(
                get_seating_chart(reservations)[0][0], "O"
            )

    def test_database_indexes(self):
        with self.app.app_context():
            indexes = inspect(db.engine).get_indexes(
                "reservations"
            )

            unique_indexes = {
                index["name"]
                for index in indexes
                if index["unique"]
            }

            self.assertIn(
                "unique_reservation_seat", unique_indexes
            )
            self.assertIn(
                "unique_reservation_ticket_number",
                unique_indexes
            )

    def test_existing_duplicate_data(self):
        with self.app.app_context():
            seat_index.drop(db.engine, checkfirst=True)
            ticket_index.drop(db.engine, checkfirst=True)

            db.session.add(Reservation(
                passengerName="Duplicate Passenger",
                seatRow=0,
                seatColumn=1,
                eTicketNumber="EXISTING"
            ))

            db.session.commit()

            with self.assertLogs(
                self.app.logger, level="WARNING"
            ) as logs:
                initialize_database()

            self.assertIn(
                "Skipped index", " ".join(logs.output)
            )
            self.assertEqual(len(get_reservations()), 2)

        response = self.reserve("1", "2")

        self.assertIn(
            b"That seat is already reserved", response.data
        )


if __name__ == "__main__":
    unittest.main()