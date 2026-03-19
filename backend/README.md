# Log Analyzer Backend

Production-grade Log Analyzer backend built with FastAPI, supporting PostgreSQL and IBM DB2 databases.

## Features

- **Multi-Database Support**: PostgreSQL and IBM DB2
- **Catalog Exploration**: Browse schemas, tables, row estimates, and indexes
- **Query Log Analysis**: Ingest and analyze database query logs
- **Analytics**: Top tables, unused tables, user access patterns, slow queries
- **Anomaly Detection**: Z-score based detection of usage spikes/drops
- **Index Hints**: Suggestions for missing indexes based on query patterns
- **Data Import**: CSV/JSON log ingestion, simulated data generation

## Requirements

- Python 3.10+
- PostgreSQL (optional, for testing)
- IBM DB2 (optional, for testing)

## Installation

1. Create a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create a `.env` file (optional, uses defaults):
```bash
cp .env.example .env
```

## Running the Server

```bash
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000` with interactive docs at `http://localhost:8000/docs`.

## Database Connections

### Testing Connections

You can test database connections via the API:

```bash
POST http://localhost:8000/api/connections/test
{
  "name": "test-postgres",
  "db_type": "postgres",
  "host": "localhost",
  "port": 5432,
  "database": "testdb",
  "username": "user",
  "password": "password"
}
```

### Creating Sample Data

Once you have a connection, generate sample logs:

```bash
POST http://localhost:8000/api/logs/simulate?conn_id=1&num_events=5000
```

Or ingest from CSV:

```bash
POST http://localhost:8000/api/logs/ingest
- Form data: conn_id, db_type, file (CSV)
```

## API Endpoints

### Health
- `GET /api/health`

### Connections
- `POST /api/connections/test` - Test a connection
- `POST /api/connections` - Create connection
- `GET /api/connections` - List connections
- `DELETE /api/connections/{id}` - Delete connection

### Catalog
- `GET /api/catalog/schemas?conn_id={id}`
- `GET /api/catalog/tables?conn_id={id}&schema={schema}`
- `GET /api/catalog/table/row-estimate?conn_id={id}&schema={schema}&table={table}`
- `GET /api/catalog/indexes?conn_id={id}&schema={schema}&table={table}`
- `GET /api/catalog/hints/indexes?conn_id={id}&schema={schema}&table={table}`

### Logs
- `POST /api/logs/ingest` - Upload CSV logs
- `GET /api/logs` - List logs with filters
- `POST /api/logs/simulate?conn_id={id}&num_events={count}`

### Analytics
- `GET /api/analytics/top-tables?conn_id={id}&start_ts={ts}&end_ts={ts}&limit={n}`
- `GET /api/analytics/unused-tables?conn_id={id}&since={ts}`
- `GET /api/analytics/table-usage?conn_id={id}&schema={s}&table={t}&start_ts={ts}&end_ts={ts}&bucket=hour|day`
- `GET /api/analytics/users-for-table?conn_id={id}&schema={s}&table={t}`
- `GET /api/analytics/user-access?conn_id={id}&username={user}`
- `GET /api/analytics/schema-summary?conn_id={id}&schema={s}`
- `GET /api/analytics/slow-queries?conn_id={id}&schema={s}&table={t}&limit={n}`
- `GET /api/analytics/anomalies?conn_id={id}&window_days={d}&z_threshold={z}`
- `GET /api/analytics/export?format=csv|json&kind=top|unused|raw`

## Architecture

```
app/
├── main.py           # FastAPI app
├── config.py         # Configuration
├── db.py            # Database connection
├── models.py        # SQLAlchemy ORM models
├── schemas.py       # Pydantic request/response schemas
├── connectors/      # Database connectors (base, postgres, db2)
├── repositories/    # Data access layer
├── services/        # Business logic
├── routes/          # API route handlers
├── utils/           # Utilities (security, parsing, time)
└── seed/            # Sample data generation
```

## Notes

- Passwords are encrypted locally using Fernet
- Query text is masked to remove sensitive literals
- Uses SQLite by default for internal metadata
- Supports both single and batch log ingestion
- Implements p95 duration calculations with NumPy
- Anomaly detection uses Z-score (|z| ≥ 2 by default)

## Environment Variables

- `DEBUG` - Enable debug mode (default: true)
- `DATABASE_URL` - SQLite/Postgres connection string (default: sqlite:///./app.db)
- `CORS_ORIGINS` - Comma-separated CORS origins
- `LOG_LEVEL` - Logging level (default: INFO)
