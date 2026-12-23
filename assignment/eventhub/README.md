# EventHub

A backend API for event ticketing, built with Django and Django REST Framework. Users can browse events, reserve seats and cancel reservations.

## How to run

```bash
git clone https://github.com/jeevanchiru17/AIRTRIBE.git
cd AIRTRIBE/assignment/eventhub
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

The API runs at http://127.0.0.1:8000/api/

## Endpoints

### Events

| Method | URL | What it does |
|---|---|---|
| GET | `/api/events/` | List all events |
| GET | `/api/events/?status=upcoming` | Filter events by status |
| GET | `/api/events/?venue=bangalore` | Filter events by venue (partial match) |
| POST | `/api/events/` | Create an event |
| GET | `/api/events/{id}/` | Get one event |
| PUT/PATCH | `/api/events/{id}/` | Update an event |
| DELETE | `/api/events/{id}/` | Delete an event and its reservations |

### Reservations

| Method | URL | What it does |
|---|---|---|
| GET | `/api/reservations/` | List all reservations |
| GET | `/api/reservations/?event_id=1` | Filter reservations by event |
| POST | `/api/reservations/` | Reserve seats (400 if not enough are left) |
| GET | `/api/reservations/{id}/` | Get one reservation |
| PUT/PATCH | `/api/reservations/{id}/` | Update a reservation (does not adjust seat counts) |
| DELETE | `/api/reservations/{id}/` | Delete a reservation (does not restore seats) |
| POST | `/api/reservations/{id}/cancel/` | Cancel a reservation and restore its seats |

## Design decision

Seats are deducted in the same `create()` method that saves the reservation. This keeps the booking logic in one place, so every reservation made through the API also updates the event's seat count.

The trade-off is that two users booking at the same moment could still oversell an event. In production I would use `transaction.atomic()` with `select_for_update()` on a database such as PostgreSQL.

## Screenshots

### Create an event

![Create an event](screenshots/create_event.png)

### Successful reservation

![Successful reservation](screenshots/reservation_success.png)

### Overbooking failure

![Overbooking failure](screenshots/overbooking_failure.png)

### Cancel a reservation

![Cancel a reservation](screenshots/cancel_reservation.png)
