from sqlalchemy.orm import Session
from typing import List, Optional
from ..repositories.analytics_repo import AnalyticsRepository
from ..repositories.catalog_repo import CatalogRepository
from ..services.connections_service import ConnectionService
from ..utils.parsing import extract_where_columns, normalize_identifier

class CatalogService:
    """Service for catalog operations."""
    
    @staticmethod
    def get_schemas(db: Session, conn_id: int) -> List[str]:
        """Get schemas from a connection."""
        connector = ConnectionService.get_connector(db, conn_id)
        if not connector:
            return CatalogRepository.get_unique_schemas(db, conn_id)
        
        schemas = connector.list_schemas()
        connector.disconnect()
        return schemas
    
    @staticmethod
    def get_tables(db: Session, conn_id: int, schema: str) -> List[str]:
        """Get tables in a schema from a connection."""
        connector = ConnectionService.get_connector(db, conn_id)
        if not connector:
            return CatalogRepository.get_unique_tables_by_schema(db, conn_id, schema)
        
        tables = connector.list_tables(schema)
        connector.disconnect()
        return tables
    
    @staticmethod
    def get_row_estimate(db: Session, conn_id: int, schema: str, table: str) -> Optional[int]:
        """Get row estimate from a connection."""
        connector = ConnectionService.get_connector(db, conn_id)
        if not connector:
            return None
        
        estimate = connector.get_row_estimate(schema, table)
        connector.disconnect()
        return estimate
    
    @staticmethod
    def get_indexes(db: Session, conn_id: int, schema: str, table: str) -> List[dict]:
        """Get indexes for a table from a connection."""
        connector = ConnectionService.get_connector(db, conn_id)
        if not connector:
            return []
        
        indexes = connector.list_indexes(schema, table)
        connector.disconnect()
        return indexes
    
    @staticmethod
    def suggest_indexes(
        db: Session,
        conn_id: int,
        schema: str,
        table: str,
        frequency_threshold: float = 0.25
    ) -> List[dict]:
        """Suggest indexes for a table based on query patterns."""
        from ..repositories.logs_repo import LogsRepository
        
        # Get all queries for this table
        logs, _ = LogsRepository.query_logs(
            db, 
            conn_id=conn_id, 
            schema=schema, 
            table=table,
            limit=10000
        )
        
        # Extract columns from WHERE clauses
        column_freq = {}
        for log in logs:
            columns = extract_where_columns(log.query_text)
            for col in columns:
                if col not in column_freq:
                    column_freq[col] = 0
                column_freq[col] += 1
        
        # Get existing indexes
        indexes = CatalogService.get_indexes(db, conn_id, schema, table)
        indexed_columns = set()
        for idx in indexes:
            if isinstance(idx, dict):
                cols = idx.get('columns', [])
                if isinstance(cols, list):
                    indexed_columns.update(cols)
                elif isinstance(cols, str):
                    indexed_columns.add(cols)
        
        # Find columns used frequently but not indexed
        total_queries = len(logs)
        suggestions = []
        
        for col, freq in sorted(column_freq.items(), key=lambda x: -x[1]):
            if col.lower() not in indexed_columns and col.upper() not in indexed_columns:
                usage_pct = freq / total_queries if total_queries > 0 else 0
                if usage_pct >= frequency_threshold:
                    suggestions.append({
                        "column": col,
                        "frequency": usage_pct,
                        "suggestion": f"CREATE INDEX idx_{table}_{col} ON {schema}.{table}({col});"
                    })
        
        return suggestions
