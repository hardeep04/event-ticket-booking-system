# Event Ticket Booking System

A full-stack event ticket booking application built with **React** and **Django REST Framework**. Users can discover upcoming events, book tickets, manage their bookings, and cancel eligible bookings. Administrators can create and manage events and update available seat counts.

**Live Demo:** [https://eventticketbooking.pythonanywhere.com](https://eventticketbooking.pythonanywhere.com)

## Tech Stack

### Frontend
- React
- Vite
- Tailwind CSS
- Axios
- React Router
- Vitest and React Testing Library

### Backend
- Python
- Django
- Django REST Framework
- Django REST Framework SimpleJWT
- SQLite
- pytest and pytest-django

## Features

### Authentication
- User registration and login.
- JWT-based authentication.
- Access token refresh.
- Protected API endpoints.

### Event Management
- View upcoming events.
- Search events by name.
- Filter events by category.
- Admin event creation, updating, and deletion.
- Add seats to existing events.
- Administrators can view past events in the event listing.

### Ticket Booking
- Book one or more tickets for an event.
- Validate ticket quantities and seat availability.
- Prevent bookings after an event has started.
- Automatically update available seats after a successful booking.
- Store the booking's total price.
- View personal booking history.
- Cancel eligible bookings and restore available seats.
- Prevent duplicate cancellations and unauthorized cancellation.

## Project Structure

```text
event-ticket-booking-system/
├── backend/
│   ├── accounts/
│   ├── bookings/
│   ├── events/
│   ├── config/
│   ├── .env.example
│   ├── manage.py
│   ├── pytest.ini
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── services/
│   │   ├── test/
│   │   ├── App.jsx
│   │   ├── App.test.jsx
│   │   └── services/api.test.js
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## Prerequisites

- Python 3.12 or later
- Node.js and npm
- Git

## Installation and Setup

Clone the repository:

```bash
git clone https://github.com/hardeep04/event-ticket-booking-system.git
cd event-ticket-booking-system
```

### 1. Backend Setup

Open a terminal in the project root:

```powershell
cd backend

python -m venv venv
.\venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
```

Create a `.env` file inside the `backend` directory.

Generate a Django secret key:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Add the generated key to `backend/.env`:

```env
DJANGO_SECRET_KEY=your-generated-secret-key
```

Apply database migrations:

```powershell
python manage.py migrate
```

Create an administrator account:

```powershell
python manage.py createsuperuser
```

Start the backend server:

```powershell
python manage.py runserver
```

The backend runs at:

`http://127.0.0.1:8000/`

### 2. Frontend Setup

Open another terminal in the project root:

```powershell
cd frontend
npm install
npm run dev
```

The frontend runs at:

`http://localhost:5173/`

The Vite development server proxies `/api` requests to the Django backend.

## API Endpoints

All API endpoints are prefixed with `/api/`.

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register/` | Register a user |
| POST | `/auth/login/` | Obtain JWT tokens |
| POST | `/auth/refresh/` | Refresh access token |
| GET | `/events/` | List events |
| POST | `/events/` | Create an event (admin) |
| GET | `/events/{id}/` | Retrieve an event (admin) |
| PUT/PATCH | `/events/{id}/` | Update an event (admin) |
| DELETE | `/events/{id}/` | Delete an event (admin) |
| POST | `/events/{id}/add-seats/` | Add seats (admin) |
| POST | `/bookings/` | Book tickets |
| GET | `/bookings/my/` | View personal bookings |
| POST | `/bookings/{id}/cancel/` | Cancel a booking |

Protected endpoints require a JWT access token in the Authorization header:

```text
Authorization: Bearer <access_token>
```

## Running Tests

### Backend Tests

From the `backend` directory, with the virtual environment activated:

```powershell
python -m pytest accounts/tests/ events/tests/ bookings/tests/ -v
```

Run Django's system check:

```powershell
python manage.py check
```

### Frontend Tests

From the `frontend` directory:

```powershell
npm run test:run
```

### Frontend Production Build

```powershell
npm run build
```

## Testing Strategy

The project uses a test-driven development approach for backend business logic.

- Tests cover authentication and registration.
- Event tests cover creation, listing, searching, filtering, permissions, and management.
- Booking tests cover ticket validation, seat availability, ownership, cancellation, and JWT protection.
- Frontend tests cover essential user flows and API authentication behavior.

The test files are organized alongside their respective backend applications and frontend modules.

## Security and Configuration

- Django's secret key is loaded from an environment variable using `python-dotenv`.
- The actual `.env` file must not be committed.
- JWT authentication protects API endpoints.
- Administrative operations require administrator permissions.
- SQLite is used as the database.

## My AI Usage

### Tools Used

- **ChatGPT:** Used as an AI development assistant throughout the assignment.

### How AI Was Used

- Analysing assignment requirements and planning the implementation.
- Planning the backend architecture and API structure.
- Supporting test-driven development by identifying business rules and writing test cases before implementation.
- Debugging test failures and refining backend business logic.
- Supporting frontend implementation and essential frontend testing.
- Reviewing project structure, dependencies, configuration, and documentation.

### Reflection

AI was used as a development aid rather than as a replacement for understanding or verification. Suggested implementations were reviewed, integrated, and tested. The development process focused on understanding the requirements, validating business rules through tests, and keeping the implementation aligned with the assignment scope.


## Screenshots

### Upcoming Events
![Upcoming Events](screenshots/01-upcoming-events.png)

### Ticket Booking
![Ticket Booking](screenshots/02-ticket-booking.png)

### My Bookings
![My Bookings](screenshots/03-my-bookings.png)

### Events Management
Note : This page is visible and accessible to Staff members only.
<br>(Create a superuser from backend to access this feature.)<br>

![Admin Management](screenshots/04-admin-management.png)

### Authentication
![Authentication](screenshots/05-authentication.png)
