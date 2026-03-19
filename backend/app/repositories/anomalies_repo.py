from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from datetime import datetime
from typing import List, Optional, Dict, Any, Set
from ..models import LogEvent

class CatalogRepository:
    """Repository for catalog queries (schema, table, index info)."""
    
    @staticmethod
    def get_unique_schemas(db: Session, conn_id: int) -> List[str]:
        """Get unique schemas from logs."""
        query = db.query(
            func.distinct(LogEvent.schema_name)
        ).filter(LogEvent.conn_id == conn_id).all()
        return [r[0] for r in query if r[0]]
    
    @staticmethod
    def get_unique_tables_by_schema(db: Session, conn_id: int, schema: str) -> List[str]:
        """Get unique tables in a schema from logs."""
        query = db.query(
            func.distinct(LogEvent.table)
        ).filter(
            LogEvent.conn_id == conn_id,
            LogEvent.schema_name == schema
        ).all()
        return [r[0] for r in query if r[0]]
    
    @staticmethod
    def get_all_tables_with_stats(
        db: Session,
        conn_id: int,
        schema: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get all tables with access statistics."""
        query = db.query(
            LogEvent.schema_name,
            LogEvent.table,
            func.count().label("accesses"),
            func.count(func.distinct(LogEvent.username)).label("unique_users"),
            func.max(LogEvent.ts).label("last_access_ts")
        ).filter(LogEvent.conn_id == conn_id)
        
        if schema:
            query = query.filter(LogEvent.schema_name == schema)
        
        query = query.group_by(
            LogEvent.schema_name, LogEvent.table
        ).order_by(LogEvent.schema_name, LogEvent.table)
        
        results = query.all()
        return [
            {
                "schema": r[0],
                "table": r[1],
                "accesses": r[2],
                "unique_users": r[3],
                "last_access_ts": r[4]
            }
            for r in results
        ]
    
    @staticmethod
    def get_unused_tables_since(
        db: Session,
        conn_id: int,
        since: datetime,
        all_tables: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Get tables not accessed since a given date."""
        logged_tables = {(r["schema"], r["table"]) for r in all_tables 
                        if r["last_access_ts"] and r["last_access_ts"] >= since}
        
        all_table_set = {(r["schema"], r["table"]) for r in all_tables}
        unused = all_table_set - logged_tables
        
        return [
            {"schema": s, "table": t}
            for s, t in sorted(unused)
        ]
