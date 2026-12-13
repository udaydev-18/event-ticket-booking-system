# EventHub - Event Ticket Booking System

EventHub is a full-stack event ticket booking application
developed for the Incubyte technical assessment.

It allows users to discover events, reserve tickets,
view booking history and cancel eligible bookings.
Administrators can manage events and seat availability.

## Features

### User
- User registration and login
- JWT-based authentication
- Browse upcoming events
- Search by name, venue and category
- Filter by date and price range
- Book available tickets
- View personal booking history
- Cancel bookings before the event starts

### Administrator
- Create, update and delete events
- Add available seats
- Role-based access control
- Manage event information

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, Tailwind CSS |
| Backend | Python, FastAPI |
| Database | SQLite |
| ORM | SQLAlchemy |
| Authentication | JWT, Argon2 |
| Backend Testing | Pytest |
| Frontend Testing | Vitest |
| Version Control | Git and GitHub |

## Project Structure

    event-ticket-booking-system/
    ├── backend/
    │   ├── app/
    │   │   ├── routers/
    │   │   ├── services/
    │   │   ├── main.py
    │   │   ├── models.py
    │   │   ├── database.py
    │   │   ├── schemas.py
    │   │   ├── security.py
    │   │   ├── config.py
    │   │   └── dependencies.py
    │   ├── tests/
    │   ├── create_admin.py
    │   ├── requirements.txt
    │   └── .env.example
    ├── frontend/
    ├── prompts/
    ├── screenshots/
    ├── reports/
    └── README.md

## Installation and Setup

### Backend

Requirements: Python, Git and pip.

    cd backend
    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt

Generate the environment configuration in PowerShell:

    python -c "import secrets; print('JWT_SECRET='+secrets.token_hex(32)); print('JWT_ALGORITHM=HS256'); print('ACCESS_TOKEN_EXPIRE_MINUTES=60')" | Out-File -Encoding ascii .env

Create an administrator account:

    python create_admin.py

Start the backend:

    python -m uvicorn app.main:app --reload

Backend: http://127.0.0.1:8000

Swagger documentation: http://127.0.0.1:8000/docs

The SQLite database is initialized automatically.

### Frontend

Requirements: Node.js and npm.

Open another terminal:

    cd frontend
    npm install
    npm run dev

Frontend: http://localhost:5173

## API Endpoints

| Method | Endpoint | Access |
|---|---|---|
| POST | /api/auth/register | Public |
| POST | /api/auth/login | Public |
| GET | /api/auth/me | Authenticated |
| POST | /api/events | Admin |
| GET | /api/events | Authenticated |
| GET | /api/events/search | Authenticated |
| PUT | /api/events/{id} | Admin |
| DELETE | /api/events/{id} | Admin |
| POST | /api/events/{id}/book | Authenticated |
| POST | /api/events/{id}/add-seats | Admin |
| GET | /api/bookings/me | Authenticated |
| POST | /api/bookings/{id}/cancel | Booking owner |

## Business Rules

- Event codes must be unique.
- Ticket quantities must be positive integers.
- Bookings cannot exceed available seats.
- Past events cannot be booked.
- Only booking owners can cancel their bookings.
- Cancelled bookings restore seat availability.
- Double cancellation is prevented.
- Historical booking totals are preserved.
- Prices are stored in integer paise.
- Event deletion preserves existing booking history.
- Booking and seat updates use database transactions.

## Testing

Backend:

    cd backend
    python -m pytest -v --cov=app

Frontend:

    cd frontend
    npx vitest run
    npm run build

Actual test reports:

- [Backend tests](reports/backend-tests.txt)
- [Frontend tests](reports/frontend-tests.txt)

## Test-Driven Development

The development workflow followed the RED-GREEN
approach for database models, authentication, event
management, booking operations and frontend utilities.

Tests were introduced before their corresponding
implementations. Git history records development
stages and AI-assisted contributions.

## Screenshots

### Login
![Login](screenshots/login.png)

### Registration
![Registration](screenshots/register.png)

### Events Dashboard
![Events](screenshots/events.png)

### My Bookings
![Bookings](screenshots/bookings.png)

### Administrator Dashboard
![Admin](screenshots/admin.png)

### API Documentation
![Swagger](screenshots/api.png)

## My AI Usage

AI tool used: ChatGPT (OpenAI).

ChatGPT assisted with:

- Understanding assessment requirements.
- Selecting the technology stack.
- Planning the database structure.
- Generating implementation code and test cases.
- Explaining authentication and booking logic.
- Developing the React interface.
- Preparing documentation and Git commands.

AI-assisted commits include co-author attribution.
Conversation records are provided in the prompts folder.

### Reflection

[Replace this paragraph with your own experience:
what you understood, tested, changed, learned and
where you relied on AI assistance.]

## Current Limitations

- SQLite is intended for this local assessment application.
- Frontend automated tests primarily cover utility functions.
- JWT tokens are stored in browser localStorage.
- Production deployment and advanced security hardening
  are outside the current implementation scope.
- Concurrent booking load testing is not included.

## Future Improvements

- PostgreSQL database support
- Payment gateway integration
- Email booking confirmations
- Additional frontend integration tests
- Production deployment

## Author

Kuruva Uday Kiran
Computer Science Engineering
