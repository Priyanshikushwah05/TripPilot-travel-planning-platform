# TripPilot

TripPilot is an AI-powered travel planning platform. Users can create trips, generate
day-by-day itineraries with AI, track budgets and expenses, get live weather forecasts
for their destination, save favorite places, and share or export their itinerary.

Built as a full-stack project to demonstrate REST API design, relational data modeling,
JWT-based authentication, third-party API integration, and AI-assisted content generation.

## Table of Contents

- [Features](#features)
- [Screenshots](#screenshots)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [API Documentation](#api-documentation)
- [What This Project Demonstrates](#what-this-project-demonstrates)
- [Known Limitations](#known-limitations)
- [Roadmap](#roadmap)
- [License](#license)

## Features

**Authentication**
- Registration and login with hashed passwords (bcrypt)
- JWT-based session authentication
- User profile management

**Trip Management**
- Full CRUD for trips (destination, dates, travelers, budget, travel style, interests)
- Ownership-scoped access control (users can only view/edit/delete their own trips)

**AI Itinerary Generation**
- Day-by-day itinerary generated from destination, duration, budget, travel style, and interests
- Structured JSON output validated against the requested trip length
- Regeneration support

**Weather Integration**
- Live forecast lookup by destination (geocoding + daily forecast)
- Per-day weather summaries attached to the itinerary

**Places Search**
- Text-based search for attractions, restaurants, and activities
- Pluggable places provider (falls back to mock data if no API key is configured)

**Budget Planning and Expense Tracking**
- Planned budget breakdown by category, derived from itinerary items
- Manual expense logging with category, amount, note, and date
- Real-time totals: budget, spent, and remaining

**Favorites**
- Save attractions, restaurants, or activities to a personal list, optionally linked to a trip

**Sharing and Export**
- Shareable, read-only itinerary links via an unguessable token (no login required to view)
- PDF export of the full itinerary

**AI Travel Assistant**
- Contextual Q&A grounded in the trip's actual data (dates, remaining budget, itinerary)
- Example: "I have 2,000 left, what can I do tomorrow?"

**Admin Dashboard**
- Aggregate system stats (user count, trip count, expense totals)
- Read-only listing of all users and trips

## Screenshots

<!--
Add screenshots of the running app here before publishing. Suggested shots:
home page, the itinerary view with generated days, and the expense tracker.
Save images in a `screenshots/` folder at the project root and reference them
with relative paths, for example:

![Home page](screenshots/home.png)
![Itinerary view](screenshots/itinerary.png)
![Expense tracker](screenshots/expenses.png)
-->

| Home | Itinerary | Expense Tracker |
|---|---|---|
| ![Home page](screenshots/home.png) | ![Itinerary view](screenshots/itinerary.png) | ![Expense tracker](screenshots/expenses.png) |

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, vanilla JavaScript |
| Backend | Python, FastAPI |
| Data validation | Pydantic |
| ORM | SQLAlchemy |
| Database | PostgreSQL |
| Authentication | JWT (python-jose), bcrypt (passlib) |
| AI | Google Gemini API |
| Weather | Open-Meteo (no API key required) |
| Places | Google Places API (optional; mock fallback included) |
| PDF generation | ReportLab |

## Architecture

```
                        TripPilot
                            |
              +-------------+-------------+
              |                           |
        HTML / CSS / JS               FastAPI
         (frontend)                   (backend)
                                          |
              +---------------+----------+----------+
              |               |                     |
         PostgreSQL     External APIs              AI
              |               |                     |
        Users, Trips,   Weather, Places      Itinerary generation,
        Expenses,       (Open-Meteo,          Travel assistant
        Favorites        Google Places)       (Gemini)
```

Request flow for a typical authenticated action:

```
Client (fetch) -> FastAPI route -> Depends(get_current_user) -> SQLAlchemy session
    -> PostgreSQL -> Pydantic response schema -> JSON back to client
```

## Project Structure

```
trippilot/
├── backend/
│   ├── app/
│   │   ├── main.py                FastAPI app instance, router registration, CORS
│   │   ├── config.py               Settings loaded from environment variables
│   │   ├── database.py             SQLAlchemy engine/session setup
│   │   ├── models/                 SQLAlchemy ORM models (User, Trip, Expense, Favorite, ...)
│   │   ├── schemas/                Pydantic request/response schemas
│   │   ├── core/
│   │   │   ├── security.py         Password hashing, JWT creation/verification
│   │   │   └── deps.py              FastAPI dependencies (auth, ownership checks)
│   │   ├── services/
│   │   │   ├── ai_service.py       Gemini integration (itinerary generation, assistant)
│   │   │   ├── weather_service.py  Open-Meteo integration
│   │   │   ├── places_service.py   Google Places integration
│   │   │   └── pdf_service.py      Itinerary PDF export
│   │   └── routers/                One router per resource (auth, trips, itinerary, ...)
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── index.html, login.html, register.html, plan.html,
    │   trips.html, itinerary.html, expenses.html, explore.html,
    │   profile.html, share.html
    ├── css/style.css
    └── js/api.js                   Shared fetch wrapper and auth helpers
```

## Getting Started

### Prerequisites

- Python 3.12+
- PostgreSQL 14+
- A free Google Gemini API key (for AI features): https://aistudio.google.com/app/apikey

### Backend setup

```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env          # then fill in the values (see below)
```

Create the database:

```sql
CREATE DATABASE trippilot;
CREATE USER trippilot_user WITH PASSWORD 'trippilot_pass';
GRANT ALL PRIVILEGES ON DATABASE trippilot TO trippilot_user;
GRANT ALL ON SCHEMA public TO trippilot_user;
```

Run the API:

```bash
uvicorn app.main:app --reload
```

The API is available at `http://127.0.0.1:8000`, with interactive documentation at
`http://127.0.0.1:8000/docs`. Tables are created automatically on first run.

### Frontend setup

The frontend has no build step.

```bash
cd frontend
python -m http.server 5500
```

Open `http://127.0.0.1:5500`.

## Environment Variables

Defined in `backend/.env` (see `backend/.env.example` for the template):

| Variable | Required | Description |
|---|---|---|
| `DATABASE_URL` | Yes | PostgreSQL connection string |
| `SECRET_KEY` | Yes | Signing key for JWTs |
| `ALGORITHM` | No | JWT signing algorithm (default: HS256) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No | Token lifetime in minutes (default: 60) |
| `GEMINI_API_KEY` | For AI features | Google Gemini API key |
| `PLACES_API_KEY` | No | Google Places API key; mock data used if omitted |
| `FRONTEND_URL` | No | Used for CORS configuration |

## API Documentation

FastAPI generates interactive API documentation automatically:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## What This Project Demonstrates

- RESTful API design with resource-based routing and consistent status codes
- Relational data modeling with foreign keys and cascading deletes (SQLAlchemy)
- JWT-based authentication and dependency-injected authorization (FastAPI `Depends`)
- Ownership-scoped access control distinguishing "not found" from "forbidden"
- Request/response validation and serialization with Pydantic
- Integration with external synchronous and asynchronous APIs (weather, places, AI)
- Structured prompt design and output validation for LLM-generated content
- Clean separation of concerns: routers, services, schemas, and models kept independent

## Known Limitations

- Places search returns mock data unless a Google Places API key is configured
- No automated test suite yet
- No database migration tooling (schema is created via `create_all`, not Alembic)
- Admin dashboard does not track live API request activity (would require middleware)

## Roadmap

- Automated tests (pytest + httpx async client)
- Alembic migrations
- Containerization (Docker, docker-compose with PostgreSQL)
- Deployment configuration (backend on a managed host, static frontend hosting)

## License

Distributed under the MIT License. See `LICENSE` for details.
