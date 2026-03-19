from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_, desc
from datetime import datetime
from typing import List, Optional, Tuple
from ..models import LogEvent
from ..schemas import LogEventCreate

class LogsRepository:
    """Repository for managing log events."""
    
    @staticmethod
    def create(db: Session, log: LogEventCreate) -> LogEvent:
        """Create a new log event."""
        db_log = LogEvent(
            ts=log.ts,
            conn_id=log.conn_id,
            db_type=log.db_type,
            database=log.database,
            schema_name=log.schema_name,
            table=log.table,
            username=log.username,
            operation=log.operation,
            duration_ms=log.duration_ms,
            rows=log.rows,
            query_text=log.query_text,
            source=log.source
        )
        db.add(db_log)
        db.commit()
        db.refresh(db_log)
        return db_log
    
    @staticmethod
    def create_batch(db: Session, logs: List[LogEventCreate]) -> int:
        """Create multiple log events and return count."""
        db_logs = [LogEvent(**log.dict()) for log in logs]
        db.add_all(db_logs)
        db.commit()
        return len(db_logs)
    
    @staticmethod
    def query_logs(
        db: Session,
        conn_id: Optional[int] = None,
        schema: Optional[str] = None,
        table: Optional[str] = None,
        username: Optional[str] = None,
        operation: Optional[str] = None,
        start_ts: Optional[datetime] = None,
        end_ts: Optional[datetime] = None,
        skip: int = 0,
        limit: int = 50
    ) -> Tuple[List[LogEvent], int]:
        """Query logs with filters and pagination."""
        query = db.query(LogEvent)
        
        if conn_id:
            query = query.filter(LogEvent.conn_id == conn_id)
        if schema:
            query = query.filter(LogEvent.schema_name == schema)
        if table:
            query = query.filter(LogEvent.table == table)
        if username:
            query = query.filter(LogEvent.username == username)
        if operation:
            query = query.filter(LogEvent.operation == operation)
        if start_ts:
            query = query.filter(LogEvent.ts >= start_ts)
        if end_ts:
            query = query.filter(LogEvent.ts <= end_ts)
        
        total = query.count()
        logs = query.order_by(desc(LogEvent.ts)).offset(skip).limit(limit).all()
        return logs, total
    
    @staticmethod
    def get_by_id(db: Session, log_id: int) -> Optional[LogEvent]:
        """Get log event by ID."""
        return db.query(LogEvent).filter(LogEvent.id == log_id).first()
    
    @staticmethod
    def get_date_range(db: Session) -> Tuple[Optional[datetime], Optional[datetime]]:
        """Get the min and max timestamps in logs."""
        result = db.query(
            func.min(LogEvent.ts),
            func.max(LogEvent.ts)
        ).first()
        return result[0], result[1] if result else (None, None)
