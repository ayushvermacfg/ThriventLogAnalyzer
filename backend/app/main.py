import sys
import os
from pathlib import Path

# Set PYTHONPATH to include backend directory for uvicorn imports
backend_dir = Path(__file__).parent.parent
if str(backend_dir) not in os.environ.get('PYTHONPATH', ''):
    os.environ['PYTHONPATH'] = str(backend_dir) + os.pathsep + os.environ.get('PYTHONPATH', '')

# Add backend directory to Python path to allow running from project root
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from starlette.responses import JSONResponse
from .config import CORS_ORIGINS, DEBUG, API_PREFIX
from .db import init_db
from .routes import health, connections, catalog, logs, analytics

# Initialize database
init_db()

app = FastAPI(
    title="Log Analyzer API",
    description="Full-stack Log Analyzer for PostgreSQL and DB2",
    version="1.0.0",
    debug=DEBUG
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=(CORS_ORIGINS if not DEBUG else ["*"]),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    return JSONResponse(
        status_code=422,
        content={"detail": str(exc)},
    )

# Include routers
app.include_router(health.router, prefix=API_PREFIX)
app.include_router(connections.router, prefix=API_PREFIX)
app.include_router(catalog.router, prefix=API_PREFIX)
app.include_router(logs.router, prefix=API_PREFIX)
app.include_router(analytics.router, prefix=API_PREFIX)

@app.get("/")
def root():
    """Root endpoint."""
    return {
        "name": "Log Analyzer API",
        "version": "1.0.0",
        "docs": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=DEBUG)
