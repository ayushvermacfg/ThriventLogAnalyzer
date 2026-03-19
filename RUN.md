# RUN.md — Getting Started with Log Analyzer

This document provides step-by-step instructions to run the complete Log Analyzer application.

## Prerequisites

- **Python 3.10+** (for backend)
- **Node.js 16+** (for frontend)
- **Git** (optional, for version control)

## Project Structure

```
Log Analyzer/
├── backend/          # FastAPI backend application
│   └── app/
├── frontend/         # React + Vite frontend application
│   └── src/
└── README.md
```

## Backend Setup

### Step 1: Create Python Virtual Environment

Open a terminal/PowerShell and navigate to the `backend` directory:

```bash
cd backend
```

Create and activate virtual environment:

```bash
# On macOS/Linux
python3 -m venv .venv
source .venv/bin/activate

# On Windows (PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# On Windows (Command Prompt)
python -m venv .venv
.venv\Scripts\activate.bat
```

### Step 2: Install Dependencies

With virtual environment activated, install required packages:

```bash
pip install -r requirements.txt
```

**Note**: First installation may take 2-3 minutes due to database driver compilation (ibm_db).

### Step 3: Start Backend Server

```bash
uvicorn app.main:app --reload --port 8000
```

Expected output:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

**Open in browser**: http://localhost:8000/docs to see interactive API documentation.

Keep this terminal open and proceed to frontend setup in a new terminal.

## Frontend Setup

### Step 1: Install Node Dependencies

Open a **new terminal/PowerShell** and navigate to the `frontend` directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

**Note**: First installation may take 1-2 minutes.

### Step 2: Start Frontend Development Server

```bash
npm run dev
```

Expected output:
```
  VITE v5.0.0  ready in 100 ms

  ➜  Local:   http://localhost:5173/
```

The browser should automatically open to http://localhost:5173.

## Using the Application

### 1. Add a Database Connection

1. Click **Settings** in the navigation (if not already there)
2. Fill in the "Add Database Connection" form:
   - **Connection Name**: e.g., `demo-postgres`
   - **Database Type**: Select PostgreSQL or DB2
   - **Host**: Database hostname (e.g., `localhost`)
   - **Port**: Default port (5432 for Postgres, 50000 for DB2)
   - **Database**: Database name
   - **Username**: Database user
   - **Password**: Database password

3. Click **Test Connection** to verify
4. Click **Create Connection** to save

### 2. Generate Sample Data

If you don't have a real database or want to test with sample data:

1. After creating a connection, find it in the "Connections" table
2. Click the **Simulate Data** button
3. This generates 5000 realistic log events automatically

### 3. Explore Analytics

1. Go to **Dashboard**:
   - Select your connection from the dropdown
   - View metric cards (total events, unique users, top table, p95 duration)
   - See top tables bar chart and unused tables list
   - Filter by time range (24h, 7d, 30d, 90d, or custom)

2. Go to **Explorer**:
   - Browse schemas and tables in the left tree
   - Select a table to see details, usage trends, and logs

### 4. Upload Real Logs

To ingest query logs from a CSV file:

1. Go to **Settings**
2. Prepare a CSV file with columns:
   ```
   ts,conn_id,db_type,database,schema,table,username,operation,duration_ms,rows,query_text,source
   ```
3. Select connection and upload file
4. Click **Upload**

## API Endpoints

Backend API available at `http://localhost:8000/api`:

```bash
# Health check
curl http://localhost:8000/api/health

# List connections
curl http://localhost:8000/api/connections

# Get schemas
curl "http://localhost:8000/api/catalog/schemas?conn_id=1"

# Simulate logs
curl -X POST "http://localhost:8000/api/logs/simulate?conn_id=1&num_events=5000"
```

Full API documentation: http://localhost:8000/docs

## Troubleshooting

### Backend Won't Start

**Error**: `ModuleNotFoundError: No module named 'ibm_db'`
- **Solution**: Ensure you're in the virtual environment and ran `pip install -r requirements.txt`
- For IBM DB2 support on Windows, you may need to install IBM DB2 drivers separately

**Error**: `Address already in use`
- **Solution**: Change port with `uvicorn app.main:app --reload --port 8001`

**Error**: `Connection refused to database`
- **Solution**: Check that your database is running and connection details are correct

### Frontend Won't Start

**Error**: `port 5173 is already in use`
- **Solution**: Kill the process using that port or use `npm run dev -- --port 5174`

**Error**: `Cannot find module`
- **Solution**: Ensure you ran `npm install` in the frontend directory

### API Connection Issues

**Error**: `Failed to fetch from http://localhost:8000`
- **Solution**: Ensure backend server is running
- Check CORS settings in `backend/app/config.py`

## Development Tips

### Backend
- Edit files in `backend/app/` → server auto-reloads with `--reload` flag
- API docs update automatically: http://localhost:8000/docs
- Database stored in `backend/app.db` (SQLite)

### Frontend
- Edit files in `frontend/src/` → browser auto-refreshes
- State persisted in localStorage (theme, saved views)
- API calls proxied through Vite to `http://localhost:8000`

### Database Testing

Test PostgreSQL connection:

```bash
curl -X POST http://localhost:8000/api/connections/test \
  -H "Content-Type: application/json" \
  -d '{
    "name": "test",
    "db_type": "postgres",
    "host": "localhost",
    "port": 5432,
    "database": "mydb",
    "username": "user",
    "password": "pass"
  }'
```

## Stopping Services

To stop the servers:

1. **Backend**: Press `Ctrl+C` in the backend terminal
2. **Frontend**: Press `Ctrl+C` in the frontend terminal
3. **Deactivate virtual environment**: `deactivate`

## Building for Production

### Frontend Build

```bash
cd frontend
npm run build
```

Creates optimized production build in `frontend/dist/`

### Backend Production

```bash
pip install gunicorn
gunicorn app.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker
```

## Environment Setup (Optional)

Create `.env` files for custom configuration:

**Backend** (`backend/.env`):
```
DEBUG=false
DATABASE_URL=postgresql://user:pass@localhost/dbname
CORS_ORIGINS=https://yourdomain.com
```

**Frontend** (Create `frontend/.env.local`):
```
VITE_API_URL=https://api.yourdomain.com
```

## Next Steps

1. ✅ Backend running on `http://localhost:8000`
2. ✅ Frontend running on `http://localhost:5173`
3. ✅ Add a database connection
4. ✅ Generate or upload sample logs
5. ✅ Explore analytics on Dashboard and Explorer pages

## Support

- **Backend Docs**: [backend/README.md](backend/README.md)
- **Frontend Docs**: [frontend/README.md](frontend/README.md)
- **Main Docs**: [README.md](README.md)
- **FastAPI Docs**: https://fastapi.tiangolo.com
- **React Docs**: https://react.dev

Enjoy analyzing your database logs! 📊
