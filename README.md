# Trekking Management System

A full-stack web application for managing trekking expeditions, allowing users to explore treks, make bookings, and manage their trekking activities. The platform provides separate interfaces and functionalities for users, staff, and administrators.

## Tech Stack

- **Backend:** Python, Flask
- **Database:** SQLite
- **ORM:** Flask-SQLAlchemy
- **Frontend:** HTML, CSS, Bootstrap, Jinja2
- **Authentication:** Flask sessions, Werkzeug password hashing

## Features

### User
- Register and log in securely.
- Browse available trekking packages.
- View trek details and availability.
- Book trekking expeditions.
- View booking history.

### Staff
- Access assigned trekking expeditions.
- Manage trek-related activities.
- View participants and booking information.

### Admin
- Manage trekking packages (Create, Read, Update, Delete).
- Manage user and staff accounts.
- Monitor bookings and trekking activities.
- Manage platform information.

## Application Architecture

The application follows a Flask-based server-side architecture:

- **Flask** handles routing, application logic, and request processing.
- **Flask-SQLAlchemy** manages database operations through ORM models.
- **SQLite** provides persistent data storage.
- **Jinja2** renders dynamic HTML templates.
- **Bootstrap** provides responsive UI components and styling.

## Project Structure

```text
trekking-management-system-mad1/
│
├── app.py
├── models.py
├── templates/
├── static/
├── instance/
└── ...
```

## Project Status

**Completed** – Core application functionality, role-based access, trekking management, booking workflows, and end-to-end testing have been implemented.

## Contribution & Repository History

This is an individual project developed as part of the Modern Application Development I (MAD I) coursework at IIT Madras.

The original development commits were made using my IIT Madras GitHub account (`23f3003308`). The repository was subsequently mirrored to my personal GitHub account (`ananya-gh-05`) while preserving the original commit history.

Both GitHub accounts belong to the same author, and the project was independently developed.


## Author

Developed as part of the Modern Application Development I (MAD I) coursework at IIT Madras.
