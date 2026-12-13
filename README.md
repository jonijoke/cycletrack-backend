# CycleTrack

A FastAPI backend for tracking cycling rides and managing bikes. Built with PostgreSQL, Alembic migrations, and JWT authentication.

## Requirements

- Python 3.12+
- Docker

## Setup

1. Clone the repository and create a virtual environment:

```bash
git clone https://github.com/jonijoke/cycletrack-backend.git
cd cycletrack-backend
python -m venv .venv
```

Activate the virtual environment and install dependencies:

```bash
# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1

# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
pip install -r requirements-dev.txt
```

2. Create a `.env` file by copying `.env.example` and fill in your database credentials and `TOKEN_KEY`:

```bash
cp .env.example .env
```

3. Start PostgreSQL and run database migrations:

```bash
docker compose up -d
alembic upgrade head
```

## Running and Usage

Start the development server:

```bash
fastapi dev main.py
```

Open the interactive Swagger UI at `http://127.0.0.1:8000/docs`.

Basic workflow in Swagger:
1. Register a user (`POST /api/users/register`).
2. Log in (`POST /api/users/login`) and copy the returned `token`.
3. Click **Authorize** at the top of the page and paste the token.
4. Add a bike (`POST /api/bikes/`, allowed types: `road`, `gravel`, `mtb`, `hybrid`, `other`).
5. Log a ride (`POST /api/rides/`) and list your bikes and rides (`GET /api/bikes/`, `GET /api/rides/`).
6. Deleting a bike (`DELETE /api/bikes/{id}`) performs a soft-delete (`is_active=False`) to preserve ride history.

## Testing

Run unit tests:

```bash
python -m unittest discover -s tests/unit -t . -v
```

Integration tests (currently only `test_users.py`) require a separate `_test` PostgreSQL database and a `.env.test` file in the project root:

```env
DATABASE_URL=postgresql+psycopg2://your-user:your-password@127.0.0.1:5433/cycletrack_test
TOKEN_KEY=your-test-token-key
```

Run integration tests:

```bash
python -m unittest discover -s tests/integration -t . -v
```

## Future Improvements

- Add integration tests for `Bike` and `Ride` 
- Goal tracker
- Frontend integration