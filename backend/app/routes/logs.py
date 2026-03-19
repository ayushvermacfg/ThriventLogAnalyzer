from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from ..db import get_db
from ..models import Connection
from ..schemas import LogEventResponse, LogIngestRequest
from ..repositories.logs_repo import LogsRepository
from ..services.ingestion_service import IngestionService

router = APIRouter(prefix="/logs", tags=["logs"])

@router.get("/")
def list_logs(
    conn_id: Optional[int] = None,
    schema: Optional[str] = None,
    table: Optional[str] = None,
    username: Optional[str] = None,
    operation: Optional[str] = None,
    start_ts: Optional[datetime] = None,
    end_ts: Optional[datetime] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """List logs with filters and pagination."""
    skip = (page - 1) * limit
    logs, total = LogsRepository.query_logs(
        db,
        conn_id=conn_id,
        schema=schema,
        table=table,
        username=username,
        operation=operation,
        start_ts=start_ts,
        end_ts=end_ts,
        skip=skip,
        limit=limit
    )
    
    return {
        "logs": [LogEventResponse.from_orm(log) for log in logs],
        "total": total,
        "page": page,
        "limit": limit
    }

@router.post("/ingest")
async def ingest_logs(
    conn_id: int = Form(...),
    db_type: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Ingest logs from CSV file."""
    try:
        content = await file.read()
        csv_content = content.decode("utf-8")
        
        ok, message = IngestionService.ingest_csv(
            db, conn_id, csv_content, db_type
        )
        
        if not ok:
            raise HTTPException(status_code=400, detail=message)
        
        return {"ok": ok, "message": message}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/ingest-json")
def ingest_logs_json(
    request: LogIngestRequest,
    db: Session = Depends(get_db)
):
    """Ingest logs from JSON records."""
    connection = db.query(Connection).filter(Connection.id == request.conn_id).first()
    if not connection:
        raise HTTPException(status_code=404, detail="Connection not found")
    
    ok, message = IngestionService.ingest_json(
        db, request.conn_id, request.records, connection.db_type
    )
    
    if not ok:
        raise HTTPException(status_code=400, detail=message)
    
    return {"ok": ok, "message": message}

@router.post("/simulate")
def simulate_logs(
    conn_id: int,
    num_events: int = Query(1000, ge=1, le=100000),
    db: Session = Depends(get_db)
):
    """Generate simulated log events."""
    try:
        from ..seed.generate_sample_logs import generate_sample_logs_for_connection
        
        count = generate_sample_logs_for_connection(db, conn_id, num_events)
        return {"ok": True, "message": f"Generated {count} simulated log events"}
    except Exception as e:
        print(f"Error simulating logs: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generating logs: {str(e)}")

@router.post("/ingest-real-data")
def ingest_real_data(
    conn_id: int,
    schema: str = Query(...),
    table: str = Query(...),
    db: Session = Depends(get_db)
):
    """Ingest real data from a specific table as log events."""
    try:
        from ..seed.ingest_real_data import ingest_real_table_data
        
        count = ingest_real_table_data(db, conn_id, schema, table)
        return {"ok": True, "message": f"Ingested {count} real data log events from {schema}.{table}"}
    except Exception as e:
        print(f"Error ingesting real data: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error ingesting real data: {str(e)}")

@router.post("/ingest-all-real-data")
def ingest_all_real_data(
    conn_id: int,
    db: Session = Depends(get_db)
):
    """Ingest real data from all tables in a connection."""
    try:
        from ..seed.ingest_real_data import ingest_all_tables_real_data
        
        count = ingest_all_tables_real_data(db, conn_id)
        return {"ok": True, "message": f"Ingested {count} real data log events from all tables"}
    except Exception as e:
        print(f"Error ingesting all real data: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error ingesting all real data: {str(e)}")
