import psycopg2
from psycopg2.extras import RealDictCursor
from typing import List, Optional, Dict, Any
from .base import DatabaseConnector

class PostgresConnector(DatabaseConnector):
    """Connector for PostgreSQL databases."""
    
    def connect(self) -> bool:
        """Establish connection to PostgreSQL."""
        try:
            self.connection = psycopg2.connect(self.connection_string)
            return True
        except Exception as e:
            print(f"Failed to connect to Postgres: {str(e)}")
            return False
    
    def disconnect(self):
        """Close PostgreSQL connection."""
        if self.connection:
            self.connection.close()
    
    def list_schemas(self) -> List[str]:
        """Get list of schemas, excluding system schemas."""
        try:
            cursor = self.connection.cursor(cursor_factory=RealDictCursor)
            cursor.execute("""
                SELECT nspname 
                FROM pg_namespace 
                WHERE nspname NOT IN ('pg_catalog', 'information_schema', 'pg_toast_temp_1')
                ORDER BY nspname
            """)
            results = cursor.fetchall()
            cursor.close()
            return [row['nspname'] for row in results]
        except Exception as e:
            print(f"Error listing schemas: {str(e)}")
            return []
    
    def list_tables(self, schema: str) -> List[str]:
        """Get list of tables in a schema."""
        try:
            cursor = self.connection.cursor(cursor_factory=RealDictCursor)
            cursor.execute("""
                SELECT tablename 
                FROM pg_tables 
                WHERE schemaname = %s
                ORDER BY tablename
            """, (schema,))
            results = cursor.fetchall()
            cursor.close()
            return [row['tablename'] for row in results]
        except Exception as e:
            print(f"Error listing tables: {str(e)}")
            return []
    
    def get_row_estimate(self, schema: str, table: str) -> Optional[int]:
        """Get estimated row count from pg_class or actual COUNT if estimate is unavailable."""
        try:
            cursor = self.connection.cursor(cursor_factory=RealDictCursor)
            
            # Try pg_class first (fast, but might be outdated)
            cursor.execute("""
                SELECT c.reltuples::bigint AS estimate
                FROM pg_class c
                JOIN pg_namespace n ON n.oid = c.relnamespace
                WHERE c.relkind = 'r' AND n.nspname = %s AND c.relname = %s
            """, (schema, table))
            result = cursor.fetchone()
            
            if result and result['estimate'] is not None and result['estimate'] >= 0:
                return int(result['estimate'])
            
            # Fallback: Get actual count from table (slower but accurate)
            try:
                cursor.execute(f"SELECT COUNT(*) as count FROM {schema}.{table}")
                count_result = cursor.fetchone()
                if count_result:
                    cursor.close()
                    return int(count_result['count'])
            except Exception:
                pass  # Table might be empty or other issue
            
            cursor.close()
            return 0  # Return 0 instead of None for consistency
        except Exception as e:
            print(f"Error getting row estimate: {str(e)}")
            return 0
    
    def list_indexes(self, schema: str, table: str) -> List[Dict[str, Any]]:
        """Get list of indexes for a table."""
        try:
            cursor = self.connection.cursor(cursor_factory=RealDictCursor)
            cursor.execute("""
                SELECT 
                    indexname as name,
                    indexdef as definition
                FROM pg_indexes
                WHERE schemaname = %s AND tablename = %s
                ORDER BY indexname
            """, (schema, table))
            results = cursor.fetchall()
            cursor.close()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Error listing indexes: {str(e)}")
            return []
    
    def execute_query(self, query: str, params: Dict = None) -> List[Dict]:
        """Execute a query and return results as list of dicts."""
        try:
            cursor = self.connection.cursor(cursor_factory=RealDictCursor)
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            results = cursor.fetchall()
            cursor.close()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Error executing query: {str(e)}")
            return []
