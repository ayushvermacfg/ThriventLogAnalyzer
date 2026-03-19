from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from ..repositories.logs_repo import LogsRepository
from ..schemas import LogEventCreate
from ..utils.security import mask_query_text
from ..services.connections_service import ConnectionService
import csv
import io

class IngestionService:
    """Service for ingesting log data."""
    
    @staticmethod
    def ingest_csv(
        db: Session,
        connection_id: int,
        csv_content: str,
        db_type: str
    ) -> tuple:
        """Ingest logs from CSV content."""
        try:
            reader = csv.DictReader(io.StringIO(csv_content))
            logs = []
            
            for row in reader:
                # Parse CSV row - expected columns:
                # ts, conn_id, db_type, database, schema, table, username, operation, duration_ms, rows, query_text, source
                log_entry = LogEventCreate(
                    ts=row['ts'],
                    conn_id=int(row.get('conn_id', connection_id)),
                    db_type=row.get('db_type', db_type),
                    database=row.get('database', ''),
                    schema_name=row.get('schema', ''),
                    table=row.get('table', ''),
                    username=row.get('username', 'unknown'),
                    operation=row.get('operation', 'SELECT'),
                    duration_ms=float(row.get('duration_ms', 0)),
                    rows=int(row.get('rows', 0)) if row.get('rows') else None,
                    query_text=mask_query_text(row.get('query_text', '')),
                    source=row.get('source', 'upload')
                )
                logs.append(log_entry)
            
            # Batch insert
            count = LogsRepository.create_batch(db, logs)
            return True, f"Successfully ingested {count} log events."
        except Exception as e:
            return False, f"Error ingesting CSV: {str(e)}"
    
    @staticmethod
    def ingest_json(
        db: Session,
        connection_id: int,
        records: List[Dict[str, Any]],
        db_type: str
    ) -> tuple:
        """Ingest logs from JSON records."""
        try:
            logs = []
            
            for record in records:
                log_entry = LogEventCreate(
                    ts=record['ts'],
                    conn_id=int(record.get('conn_id', connection_id)),
                    db_type=record.get('db_type', db_type),
                    database=record.get('database', ''),
                    schema=record.get('schema', ''),
                    table=record.get('table', ''),
                    username=record.get('username', 'unknown'),
                    operation=record.get('operation', 'SELECT'),
                    duration_ms=float(record.get('duration_ms', 0)),
                    rows=int(record.get('rows', 0)) if record.get('rows') else None,
                    query_text=mask_query_text(record.get('query_text', '')),
                    source=record.get('source', 'upload')
                )
                logs.append(log_entry)
            
            # Batch insert
            count = LogsRepository.create_batch(db, logs)
            return True, f"Successfully ingested {count} log events."
        except Exception as e:
            return False, f"Error ingesting JSON: {str(e)}"
