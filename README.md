# AI Logistic

Web application for managing shipments, warehouses, and delivery tracking. The project consists of a FastAPI backend, PostgreSQL, and a Vue frontend with a Google Gemini-powered AI assistant.

## Features

- user registration and JWT authentication;
- shipment creation and listing;
- shipment statuses and tracking history;
- warehouses and warehouse employees;
- shipment issue reporting;
- Logi AI for questions about the user's own shipments;
- responsive dark dashboard.

## Structure

```text
backend/       FastAPI API, business logic, and SQLAlchemy models
alembic/       database migrations
frontend/      Vue 3 + Vite interface
Dockerfile     backend image
docker-compose.yaml  backend and PostgreSQL
```

## Requirements

- Python 3.12+
- Node.js 20+
- npm
- Docker Desktop (to run PostgreSQL and the backend in containers)
- Google Gemini API key for the AI assistant

## Environment Setup

Create a `.env` file in the project root. The `.env` file must not be committed to Git.

```env
DATABASE_NAME=ai_logistic
DATABASE_HOSTNAME=localhost
DATABASE_PORT=5432
DATABASE_USERNAME=postgres
DATABASE_PASSWORD=your_postgres_password

SECRET_KEY=replace_with_a_long_random_secret
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
PASSWORD_RESET_TOKEN_EXPIRE_MINUTES=30

GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.6-flash
```

Variable names must match the fields in `backend/core/config.py`. Never publish the API key, `SECRET_KEY`, or real passwords.

## Running with Docker

1. Start PostgreSQL and the backend:

```powershell
docker compose up --build
```

2. In a separate terminal, apply the migrations:

```powershell
docker compose exec backend alembic upgrade head
```

3. Optionally populate the database with test data:

```powershell
docker compose exec backend python backend/seed.py
```

The backend will be available at `http://localhost:8000`.

API documentation:

- Swagger UI: `http://localhost:8000/docs`
- OpenAPI JSON: `http://localhost:8000/openapi.json`

## Running the Backend Locally

Create and activate a virtual environment, then install the dependencies:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Start PostgreSQL and run the migrations:

```powershell
alembic upgrade head
python backend/seed.py
```

Start the API:

```powershell
uvicorn backend.main:app --reload --port 8000
```

## Running the Frontend

In a new terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the address printed by Vite, usually `http://localhost:5173/`. If the port is busy, Vite automatically selects another one, such as `http://localhost:5174/`.

The frontend connects to the backend at `http://localhost:8000`. To use another address, set it in `frontend/.env`:

```env
VITE_API_URL=http://localhost:8000
```

Check the production build:

```powershell
npm run build
```

## Test Accounts

After running `python backend/seed.py`, the following development accounts are available:

| Role | Email | Password |
|---|---|---|
| Customer | `customer1@test.com` | `password123` |
| Customer | `customer2@test.com` | `password123` |
| Warehouse manager | `manager.astana@test.com` | `password123` |
| Warehouse manager | `manager.almaty@test.com` | `password123` |
| Admin | `admin@test.com` | `password123` |

These accounts are for local development only. Replace them in production and use secure passwords.

## Main API Endpoints

All endpoints except registration and login require this header:

```http
Authorization: Bearer <access_token>
```

### Auth

- `POST /api/auth/register` — register a user;
- `POST /api/auth/login` — sign in using form fields `username` and `password`;
- `GET /api/auth/me` — get the current user;
- `PATCH /api/auth/me` — update the profile.

### Shipments

- `POST /shipment` — create a shipment;
- `GET /shipment` — get the current user's shipments;
- `GET /shipment/{shipment_id}` — get a shipment by ID;
- `GET /shipment/tracking/{tracking_number}` — get a shipment by tracking number.

### Tracking and issues

- `GET /shipments/{shipment_id}/tracking` — get status history;
- `GET /shipments/{shipment_id}/tracking/latest` — get the latest tracking event;
- `POST /shipments/{shipment_id}/tracking-events` — add a tracking event;
- `GET /shipments/{shipment_id}/issues` — list shipment issues;
- `POST /shipments/{shipment_id}/issues` — create a shipment issue.

### AI

- `POST /ai/chat` — ask the AI assistant a question.

Example request body:

```json
{
  "message": "Where is my shipment LOGI-123456?"
}
```

The AI assistant sends requests to Gemini. A `429 RESOURCE_EXHAUSTED` response means that the Google API quota has been exhausted; it does not mean that the frontend or FastAPI route is broken. A `404 NOT_FOUND` response usually means the configured `GEMINI_MODEL` is unavailable for the current API key. Check the project quota and the `GEMINI_MODEL` value.

## Validation

Backend:

```powershell
python -m compileall -q backend
```

Frontend:

```powershell
cd frontend
npm run build
```

## Known Limitations

- AI conversation history is not stored in the database yet;
- some dashboard actions are currently UI placeholders;
- the seed script should not be run against an already seeded database;
- the AI assistant depends on the available Google Gemini quota.
