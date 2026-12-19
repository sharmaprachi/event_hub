# EventHub

EventHub is a REST API built using Django and Django REST Framework for managing events and ticket reservations.

## Features

- Create, view, update and delete events.
- Create and view reservations.
- Track available seats for each event.
- Prevent reservations exceeding available seats.
- Cancel reservations and restore available seats.
- Filter events by status and venue.
- Filter reservations by event ID.
- Log incoming HTTP requests using custom middleware.

## Tech Stack

- Python
- Django
- Django REST Framework
- SQLite

## Project Setup

### 1. Clone the repository

```bash
git clone <your-github-repository-url>
cd eventhub
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Apply database migrations

```bash
python manage.py migrate
```

### 5. Start the development server

```bash
python manage.py runserver 8001
```

The API will be available at:

`http://127.0.0.1:8001/api/`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/events/` | List all events |
| POST | `/api/events/` | Create an event |
| GET | `/api/events/{id}/` | Retrieve an event |
| PUT/PATCH | `/api/events/{id}/` | Update an event |
| DELETE | `/api/events/{id}/` | Delete an event |
| GET | `/api/reservations/` | List reservations |
| POST | `/api/reservations/` | Create a reservation |
| GET | `/api/reservations/{id}/` | Retrieve a reservation |
| POST | `/api/reservations/{id}/cancel/` | Cancel a reservation |

## Query Parameters

### Event filters

- `/api/events/?status=upcoming`
- `/api/events/?venue=bang`

### Reservation filters

- `/api/reservations/?event_id=1`

## Design Decisions

1. Django ORM is used for database operations and managing relationships between events and reservations.
2. Django REST Framework ModelSerializers handle data validation and serialization.
3. Reservation creation checks event status and seat availability before deducting seats.
4. Cancelling a reservation restores the reserved seats and prevents duplicate cancellations.
5. Custom middleware logs the HTTP method, request path, response status code and request processing duration.

## Request Logging

A custom `RequestLoggingMiddleware` records details of incoming API requests, including their processing time.

## Future Improvements

- Use database transactions and row-level locking to prevent race conditions during concurrent reservations.
- Add authentication and authorization.
- Add automated API tests.
