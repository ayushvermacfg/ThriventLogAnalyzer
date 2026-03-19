from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_
from datetime import datetime
from typing import List, Optional, Dict, Any
from ..models import LogEvent

class AnalyticsRepository:
    """Repository for analytics queries."""
    
    @staticmethod
    def get_top_tables(
        db: Session,
        conn_id: Optional[int] = None,
        start_ts: Optional[datetime] = None,
        end_ts: Optional[datetime] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Get top accessed tables."""
        query = db.query(
            LogEvent.conn_id,
            LogEvent.schema_name,
            LogEvent.table,
            func.count().label("total_accesses"),
            func.count(func.distinct(LogEvent.username)).label("unique_users"),
            func.max(LogEvent.ts).label("last_access_ts")
        )
        
        if conn_id:
            query = query.filter(LogEvent.conn_id == conn_id)
        if start_ts:
            query = query.filter(LogEvent.ts >= start_ts)
        if end_ts:
            query = query.filter(LogEvent.ts <= end_ts)
        
        query = query.group_by(
            LogEvent.conn_id, LogEvent.schema_name, LogEvent.table
        ).order_by(desc("total_accesses")).limit(limit)
        
        results = query.all()
        return [
            {
                "conn_id": r[0],
                "schema": r[1],
                "table": r[2],
                "total_accesses": r[3],
                "unique_users": r[4],
                "last_access_ts": r[5]
            }
            for r in results
        ]
    
    @staticmethod
    def get_table_by_time_range(
        db: Session,
        schema: str,
        table: str,
        conn_id: int,
        start_ts: datetime,
        end_ts: datetime
    ) -> List[Dict[str, Any]]:
        """Get table metrics over time range."""
        query = db.query(
            LogEvent.conn_id,
            LogEvent.schema_name,
            LogEvent.table,
            func.count().label("accesses"),
            func.count(func.distinct(LogEvent.username)).label("unique_users"),
            func.avg(LogEvent.duration_ms).label("avg_duration_ms")
        ).filter(
            LogEvent.conn_id == conn_id,
            LogEvent.schema_name == schema,
            LogEvent.table == table,
            LogEvent.ts >= start_ts,
            LogEvent.ts <= end_ts
        ).group_by(
            LogEvent.conn_id, LogEvent.schema_name, LogEvent.table
        )
        
        result = query.first()
        if result:
            return [{
                "conn_id": result[0],
                "schema": result[1],
                "table": result[2],
                "accesses": result[3],
                "unique_users": result[4],
                "avg_duration_ms": result[5]
            }]
        return []
    
    @staticmethod
    def get_users_for_table(
        db: Session,
        schema: str,
        table: str,
        conn_id: int,
        start_ts: Optional[datetime] = None,
        end_ts: Optional[datetime] = None
    ) -> List[Dict[str, Any]]:
        """Get users who accessed a table."""
        query = db.query(
            LogEvent.username,
            func.count().label("accesses"),
            func.max(LogEvent.ts).label("last_access_ts")
        ).filter(
            LogEvent.conn_id == conn_id,
            LogEvent.schema_name == schema,
            LogEvent.table == table
        )
        
        if start_ts:
            query = query.filter(LogEvent.ts >= start_ts)
        if end_ts:
            query = query.filter(LogEvent.ts <= end_ts)
        
        query = query.group_by(LogEvent.username).order_by(desc("accesses"))
        
        results = query.all()
        return [
            {
                "username": r[0],
                "accesses": r[1],
                "last_access_ts": r[2]
            }
            for r in results
        ]
    
    @staticmethod
    def get_user_access(
        db: Session,
        username: str,
        conn_id: int,
        start_ts: Optional[datetime] = None,
        end_ts: Optional[datetime] = None
    ) -> List[Dict[str, Any]]:
        """Get tables accessed by a user."""
        query = db.query(
            LogEvent.schema_name,
            LogEvent.table,
            func.count().label("accesses"),
            func.max(LogEvent.ts).label("last_access_ts")
        ).filter(
            LogEvent.conn_id == conn_id,
            LogEvent.username == username
        )
        
        if start_ts:
            query = query.filter(LogEvent.ts >= start_ts)
        if end_ts:
            query = query.filter(LogEvent.ts <= end_ts)
        
        query = query.group_by(
            LogEvent.schema, LogEvent.table
        ).order_by(desc("accesses"))
        
        results = query.all()
        return [
            {
                "schema": r[0],
                "table": r[1],
                "accesses": r[2],
                "last_access_ts": r[3]
            }
            for r in results
        ]
    
    @staticmethod
    def get_schema_summary(
        db: Session,
        schema: str,
        conn_id: int,
        start_ts: Optional[datetime] = None,
        end_ts: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Get summary stats for a schema."""
        query = db.query(
            func.count().label("total_accesses"),
            func.count(func.distinct(LogEvent.username)).label("unique_users"),
            func.count(func.distinct(LogEvent.table)).label("num_tables")
        ).filter(
            LogEvent.conn_id == conn_id,
            LogEvent.schema_name == schema
        )
        
        if start_ts:
            query = query.filter(LogEvent.ts >= start_ts)
        if end_ts:
            query = query.filter(LogEvent.ts <= end_ts)
        
        result = query.first()
        if result:
            return {
                "schema": schema,
                "total_accesses": result[0],
                "unique_users": result[1],
                "num_tables": result[2]
            }
        return {
            "schema": schema,
            "total_accesses": 0,
            "unique_users": 0,
            "num_tables": 0
        }
    
    @staticmethod
    def get_slow_queries(
        db: Session,
        schema: str,
        table: str,
        conn_id: int,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Get slowest queries for a table."""
        query = db.query(
            LogEvent.ts,
            LogEvent.username,
            LogEvent.operation,
            LogEvent.duration_ms,
            LogEvent.query_text
        ).filter(
            LogEvent.conn_id == conn_id,
            LogEvent.schema == schema,
            LogEvent.table == table
        ).order_by(desc(LogEvent.duration_ms)).limit(limit)
        
        results = query.all()
        return [
            {
                "ts": r[0],
                "username": r[1],
                "operation": r[2],
                "duration_ms": r[3],
                "query_text": r[4]
            }
            for r in results
        ]
