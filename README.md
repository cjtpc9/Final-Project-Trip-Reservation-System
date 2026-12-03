# Trip Reservation System

IT 4320 Software Engineering - Final Project

## Project Description

A web-based reservation system that allows students to reserve
seats on a bus for a hackathon trip. Administrators will be able
to view seat availability, manage reservations, and view total sales.

## Technologies

- Python
- Flask
- SQLAlchemy
- SQLite
- Docker
- Docker Compose
- GitHub
- Jira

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
instructor. Database operations will use SQLAlchemy.

The reservations.db file is intentionally excluded from GitHub
because it contains passenger information and administrator
credentials. Each team member must use a local copy from Canvas.

Do not run schema.sql against the existing database because
it will delete the existing tables and their records.

## Team Workflow

- Pull the latest changes before starting development.
- Create a separate branch for each assigned feature.
- Commit changes with descriptive commit messages.
- Submit a pull request when a feature is ready for review.
- Test changes before merging into the main branch.
- Track assigned tasks and progress in Jira.

## Project Status

Initial Flask application, Docker environment, and database
connection have been configured and tested. Additional features
will be developed by the team.