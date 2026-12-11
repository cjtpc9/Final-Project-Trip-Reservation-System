# Trip Reservation System

IT 4320 Software Engineering - Final Project  
Team 3

## Project Description

A web-based reservation system that allows students to reserve
seats on a bus for a hackathon trip. Administrators can view
seat availability, manage reservations, and view total sales.

## Team Members

- Cole Taddei
- Brendan Gordon
- Carter Maupin
- Josh Goestenkors

## Technologies

- Python
- Flask
- SQLAlchemy
- SQLite
- Docker
- Docker Compose
- GitHub
- Jira

## Application Features

- Main menu and page navigation
- Student reservation form with input validation
- Seating chart with 12 rows and 4 seats per row
- Duplicate seat reservation prevention
- Reservation confirmation code generation
- Administrator login and logout
- Administrator dashboard
- Total sales calculation
- Reservation deletion
- Persistent database storage

## Seat Pricing

Each row uses the following pricing:

| Column | Price |
|--------|-------|
| 1 | $100 |
| 2 | $75 |
| 3 | $50 |
| 4 | $100 |

The bus has a total capacity of 48 passengers.

## Setup Instructions

1. Clone this repository using GitHub Desktop.
2. Download the Final Project data files from Canvas.
3. Extract the downloaded ZIP file.
4. Copy reservations.db into the main project folder.
5. Open the repository in Visual Studio Code.
6. Start Docker Desktop.
7. Open a terminal in the project folder and run:

```bash
docker compose up --build -d
```

8. Open http://localhost:5006 in your browser.

To stop the application, run:

```bash
docker compose down
```

## Database

The application uses the SQLite database provided by the
instructor. Database operations are handled through SQLAlchemy.

The reservations.db file is intentionally excluded from GitHub
because it contains passenger information and administrator
credentials. Use the original database provided through Canvas.

Do not run schema.sql against the existing database because
it will delete the existing tables and their records.

## Testing

The project includes 4 unit tests and 9 integration tests in
test_reservation_system.py.

To run the automated tests, start the Docker container and run:

```bash
docker compose exec -T web python -m unittest -v test_reservation_system
```

All 13 automated tests passed during final testing. Tests use
temporary databases to avoid modifying the original reservations.

Manual testing also verified reservation creation, duplicate
booking prevention, administrator login, reservation deletion,
total sales calculations, and database persistence after
restarting Docker.

## Team Workflow

- GitHub was used for version control and collaboration.
- Separate branches were used for feature development.
- Pull requests were used to integrate completed features.
- Jira was used to organize tasks and track sprint progress.
- Group messaging was used for team communication.

## Project Status

All required application features have been implemented and
tested. The application is intended for local classroom use.

The supplied administrator credentials and development server
configuration are not intended for production use. Databases
containing pre-existing duplicate records may prevent unique
indexes from being created, limiting concurrent booking protection.