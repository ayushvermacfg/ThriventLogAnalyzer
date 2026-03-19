from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
import csv
import json
from io import StringIO
from fastapi.responses import StreamingResponse
from ..db import get_db
from ..services.analytics_service import AnalyticsService
from ..repositories.logs_repo import LogsRepository
from ..repositories.access_repo import AccessRepository

router = APIRouter(prefix="/analytics", tags=["analytics"])

@router.get("/top-tables")
def get_top_tables(
    conn_id: Optional[int] = None,
    start_ts: Optional[datetime] = None,
    end_ts: Optional[datetime] = None,
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get top accessed tables."""
    tables = AnalyticsService.get_top_tables(
        db, conn_id=conn_id, start_ts=start_ts, end_ts=end_ts, limit=limit
    )
    return {"tables": tables}

@router.get("/unused-tables")
def get_unused_tables(
    conn_id: int,
    since: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    """Get tables not accessed since a date."""
    if since is None:
        from ..utils.time import get_preset_range
        since, _ = get_preset_range("30d")
    
    unused = AnalyticsService.get_unused_tables(db, conn_id, since)
    return {"unused_tables": unused}

@router.get("/table-usage")
def get_table_usage(
    conn_id: int,
    schema: str = Query(...),
    table: str = Query(...),
    start_ts: Optional[datetime] = None,
    end_ts: Optional[datetime] = None,
    bucket: str = Query("hour", regex="^(hour|day)$"),
    db: Session = Depends(get_db)
):
    """Get usage time series for a table."""
    if start_ts is None or end_ts is None:
        from ..utils.time import get_preset_range
        start_ts, end_ts = get_preset_range("7d")
    
    usage = AnalyticsService.get_table_usage_time_series(
        db, schema, table, conn_id, start_ts, end_ts, bucket
    )
    return {"usage": usage}

@router.get("/users-for-table")
def get_users_for_table(
    conn_id: int,
    schema: str = Query(...),
    table: str = Query(...),
    start_ts: Optional[datetime] = None,
    end_ts: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    """Get users who accessed a table."""
    users = AnalyticsService.get_users_for_table(
        db, schema, table, conn_id, start_ts, end_ts
    )
    return {"users": users}

@router.get("/user-access")
def get_user_access(
    conn_id: int,
    username: str = Query(...),
    start_ts: Optional[datetime] = None,
    end_ts: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    """Get tables accessed by a user."""
    tables = AnalyticsService.get_user_access(
        db, username, conn_id, start_ts, end_ts
    )
    return {"tables": tables}

@router.get("/schema-summary")
def get_schema_summary(
    conn_id: int,
    schema: str = Query(...),
    start_ts: Optional[datetime] = None,
    end_ts: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    """Get summary stats for a schema."""
    summary = AnalyticsService.get_schema_summary(
        db, schema, conn_id, start_ts, end_ts
    )
    return {"summary": summary}

@router.get("/slow-queries")
def get_slow_queries(
    conn_id: int,
    schema: str = Query(...),
    table: str = Query(...),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get slow queries for a table."""
    queries = AnalyticsService.get_slow_queries(
        db, schema, table, conn_id, limit
    )
    return {"queries": queries}

@router.get("/anomalies")
def detect_anomalies(
    conn_id: int,
    window_days: int = Query(14, ge=1),
    z_threshold: float = Query(2.0, ge=0),
    db: Session = Depends(get_db)
):
    """Detect anomalies in table access patterns."""
    anomalies = AnalyticsService.detect_anomalies(
        db, conn_id, window_days, z_threshold
    )
    return {"anomalies": anomalies}

@router.get("/export")
def export_analytics(
    format: str = Query("csv", regex="^(csv|json)$"),
    kind: str = Query("top", regex="^(top|unused|user-table|raw)$"),
    conn_id: Optional[int] = None,
    schema: Optional[str] = None,
    table: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Export analytics data."""
    # For this example, export logs in the requested format
    logs, _ = LogsRepository.query_logs(
        db, conn_id=conn_id, schema=schema, table=table, limit=10000
    )
    
    if format == "csv":
        output = StringIO()
        writer = csv.DictWriter(
            output,
            fieldnames=["id", "ts", "conn_id", "schema", "table", "username", "operation", "duration_ms"]
        )
        writer.writeheader()
        for log in logs:
            writer.writerow({
                "id": log.id,
                "ts": log.ts,
                "conn_id": log.conn_id,
                "schema": log.schema_name,
                "table": log.table,
                "username": log.username,
                "operation": log.operation,
                "duration_ms": log.duration_ms
            })
        
        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=analytics.csv"}
        )
    else:
        data = [
            {
                "id": log.id,
                "ts": log.ts.isoformat(),
                "conn_id": log.conn_id,
                "schema": log.schema_name,
                "table": log.table,
                "username": log.username,
                "operation": log.operation,
                "duration_ms": log.duration_ms
            }
            for log in logs
        ]
        return StreamingResponse(
            iter([json.dumps(data)]),
            media_type="application/json",
            headers={"Content-Disposition": "attachment; filename=analytics.json"}
        )

@router.get("/table-users")
def get_table_users(
    conn_id: int,
    schema: str = Query(...),
    table: str = Query(...),
    db: Session = Depends(get_db)
):
    """Get users who accessed a table with their statistics."""
    try:
        users = AccessRepository.get_users_for_table(db, conn_id, schema, table)
        return {"users": users}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/table-access-summary")
def get_table_access_summary(
    conn_id: int,
    schema: str = Query(...),
    table: str = Query(...),
    db: Session = Depends(get_db)
):
    """Get comprehensive access summary for a table."""
    try:
        summary = AccessRepository.get_table_access_summary(db, conn_id, schema, table)
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/schema-access-stats")
def get_schema_access_stats(
    conn_id: int,
    schema: str = Query(...),
    db: Session = Depends(get_db)
):
    """Get access stats for all tables in a schema."""
    try:
        stats = AccessRepository.get_table_access_by_schema(db, conn_id, schema)
        return {"tables": stats}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
