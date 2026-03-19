# Log Analyzer — Full Stack Application

A production-ready database log analyzer supporting PostgreSQL and IBM DB2. Built with **React + Vite** (frontend) and **FastAPI** (backend).

## 🚀 Quick Start

### Prerequisites
- **Backend**: Python 3.10+
- **Frontend**: Node.js 16+

### Backend Setup

1. Navigate to backend:
```bash
cd backend
```

2. Create virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Start development server:
```bash
uvicorn app.main:app --reload --port 8000
```

Backend will be available at `http://localhost:8000` with API docs at `/docs`.

### Frontend Setup

1. In a new terminal, navigate to frontend:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start development server:
```bash
npm run dev
```

Frontend will open at `http://localhost:5173`.

## 📊 Getting Started

1. **Add a Connection**: Go to Settings → Add connection (PostgreSQL or DB2)
2. **Test Connection**: Click "Test Connection" to verify
3. **Generate Sample Data**: Click "Simulate Data" to populate with 5000 sample logs
4. **Explore**: Go to Dashboard or Explorer to view analytics

## 🎯 Key Features

### Dashboard
- **Metrics**: Total events, unique users, top table, p95 duration
- **Top Tables**: Bar chart and table view
- **Unused Tables**: Tables not accessed in last 30 days
- **Time Range Filters**: 24h, 7d, 30d, 90d, or custom

### Explorer
- **Schema Tree**: Expandable tree view of all schemas and tables
- **Table Details**: Row estimates, indexes, usage trends
- **Usage Chart**: Hourly/daily breakdown of table access
- **Logs**: Paginated query log viewer with filters

### Settings
- **Manage Connections**: Create, test, delete database connections
- **Upload Logs**: Import CSV files with query logs
- **Simulate Data**: Generate realistic sample logs for demo

## 📁 Project Structure

```
Log Analyzer/
├── backend/
│   ├── app/
│   │   ├── models.py         # SQLAlchemy ORM models
│   │   ├── schemas.py        # Pydantic request/response schemas
│   │   ├── connectors/       # Database connectors
│   │   ├── repositories/     # Data access layer
│   │   ├── services/         # Business logic
│   │   ├── routes/           # API endpoints
│   │   └── seed/             # Sample data generation
│   ├── requirements.txt
│   └── README.md
└── frontend/
    ├── src/
    │   ├── components/       # React components
    │   ├── pages/            # Page components
    │   ├── api/              # API client
    │   ├── store/            # Zustand state
    │   └── styles/           # Global CSS
    ├── package.json
    ├── vite.config.js
    └── README.md
```

## 🔌 API Endpoints

All endpoints available at `http://localhost:8000/api`:

### Connections
- `POST /connections/test` - Test a connection
- `POST /connections` - Create new connection
- `GET /connections` - List all connections
- `DELETE /connections/{id}` - Delete connection

### Catalog
- `GET /catalog/schemas?conn_id={id}` - List schemas
- `GET /catalog/tables?conn_id={id}&schema={schema}` - List tables
- `GET /catalog/table/row-estimate?conn_id={id}&schema={schema}&table={table}` - Get row count
- `GET /catalog/indexes?conn_id={id}&schema={schema}&table={table}` - Get indexes
- `GET /catalog/hints/indexes?conn_id={id}&schema={schema}&table={table}` - Get index suggestions

### Logs
- `GET /logs` - List logs with filters and pagination
- `POST /logs/ingest` - Upload CSV log file
- `POST /logs/simulate?conn_id={id}&num_events={count}` - Generate sample logs

### Analytics
- `GET /analytics/top-tables` - Top accessed tables
- `GET /analytics/unused-tables` - Tables not accessed since date
- `GET /analytics/table-usage` - Usage time series
- `GET /analytics/users-for-table` - Users accessing a table
- `GET /analytics/user-access` - Tables accessed by user
- `GET /analytics/schema-summary` - Schema statistics
- `GET /analytics/slow-queries` - Slowest queries
- `GET /analytics/anomalies` - Anomalies (Z-score based)
- `GET /analytics/export` - Export analytics (CSV/JSON)

## 🎨 UI Features

- **Dark/Light Theme**: Toggle with 🌙/☀️ button
- **Responsive Design**: Works on desktop and tablet
- **Time Range Presets**: Quick filters (24h, 7d, 30d, 90d, custom)
- **Interactive Charts**: Recharts for visualizations
- **Pagination**: Server-side pagination for logs
- **Error Handling**: User-friendly error messages

## 🔐 Security

- Passwords encrypted locally (Fernet cipher)
- Query text masked to hide sensitive data
- No credentials stored in frontend
- CORS enabled for local development

## 📝 Sample CSV Format

For `/logs/ingest`, use this CSV format:

```csv
ts,conn_id,db_type,database,schema,table,username,operation,duration_ms,rows,query_text,source
2024-01-15T10:30:00,1,postgres,mydb,analytics,users,john.doe,SELECT,125.5,1000,SELECT * FROM users WHERE id = ?,upload
```

## 🚀 Production Notes

- Uses SQLite by default (suitable for local dev; use PostgreSQL for production)
- No authentication layer included (add via JWT/OAuth if needed)
- No automated backups (implement backup strategy)
- No containerization (add Docker for more complex deployments)

## 📚 Technology Stack

**Backend**
- FastAPI
- SQLAlchemy (sync)
- Pydantic
- psycopg2-binary (PostgreSQL)
- ibm_db (IBM DB2)
- NumPy, Pandas

**Frontend**
- React 18
- React Router
- Vite
- Axios
- Zustand
- Recharts
- Dayjs

## 💡 Tips

1. **Slow Startup**: First backend startup may be slow due to dependency imports
2. **DB2 Connection**: Ensure ibm_db drivers are installed on system
3. **Timestamps**: Use ISO 8601 format (YYYY-MM-DDTHH:mm:simul[.sss][Z])
4. **Large Datasets**: For >100k logs, consider pagination and archival
5. **Index Suggestions**: Appear only if column usage ≥ 25% threshold

## 📖 Further Reading

- Backend: [backend/README.md](backend/README.md)
- Frontend: [frontend/README.md](frontend/README.md)
- FastAPI: https://fastapi.tiangolo.com
- React: https://react.dev
- Vite: https://vitejs.dev
