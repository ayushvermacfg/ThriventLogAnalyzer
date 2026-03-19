import ibm_db
from typing import List, Optional, Dict, Any
from .base import DatabaseConnector

class DB2Connector(DatabaseConnector):
    """Connector for IBM DB2 databases."""
    
    def __init__(self, connection_string: str):
        super().__init__(connection_string)
        self.connection = None
    
    def connect(self) -> bool:
        """Establish connection to DB2."""
        try:
            # IBM DB2 connection string format: 
            # DATABASE=dbname;HOSTNAME=host;PORT=port;UID=user;PWD=password;
            self.connection = ibm_db.connect(self.connection_string, "", "")
            return True
        except Exception as e:
            print(f"Failed to connect to DB2: {str(e)}")
            return False
    
    def disconnect(self):
        """Close DB2 connection."""
        if self.connection:
            try:
                ibm_db.close(self.connection)
            except:
                pass
    
    def list_schemas(self) -> List[str]:
        """Get list of schemas, excluding system schemas."""
        try:
            query = """
                SELECT DISTINCT tabschema 
                FROM syscat.tables 
                WHERE type='T' 
                  AND tabschema NOT IN ('SYSIBM', 'SYSCAT', 'SYSSTAT', 'SYSTOOLS', 'NULLID')
                ORDER BY tabschema
            """
            stmt = ibm_db.exec_immediate(self.connection, query)
            schemas = []
            while ibm_db.fetch_row(stmt):
                schema = ibm_db.result(stmt, 0)
                if schema and schema.strip():
                    schemas.append(schema.strip())
            ibm_db.free_stmt(stmt)
            return schemas
        except Exception as e:
            print(f"Error listing schemas: {str(e)}")
            return []
    
    def list_tables(self, schema: str) -> List[str]:
        """Get list of tables in a schema."""
        try:
            query = f"""
                SELECT tabname 
                FROM syscat.tables 
                WHERE tabschema = '{schema.upper()}' AND type='T'
                ORDER BY tabname
            """
            stmt = ibm_db.exec_immediate(self.connection, query)
            tables = []
            while ibm_db.fetch_row(stmt):
                table = ibm_db.result(stmt, 0)
                if table and table.strip():
                    tables.append(table.strip())
            ibm_db.free_stmt(stmt)
            return tables
        except Exception as e:
            print(f"Error listing tables: {str(e)}")
            return []
    
    def get_row_estimate(self, schema: str, table: str) -> Optional[int]:
        """Get estimated row count from syscat.tables (CARD field)."""
        try:
            query = f"""
                SELECT card 
                FROM syscat.tables 
                WHERE tabschema = '{schema.upper()}' AND tabname = '{table.upper()}'
            """
            stmt = ibm_db.exec_immediate(self.connection, query)
            if ibm_db.fetch_row(stmt):
                card = ibm_db.result(stmt, 0)
                ibm_db.free_stmt(stmt)
                if card and int(card) > 0:
                    return int(card)
            ibm_db.free_stmt(stmt)
            return None
        except Exception as e:
            print(f"Error getting row estimate: {str(e)}")
            return None
    
    def list_indexes(self, schema: str, table: str) -> List[Dict[str, Any]]:
        """Get list of indexes for a table."""
        try:
            query = f"""
                SELECT 
                    indexname as NAME,
                    uniquerule as UNIQUE_RULE
                FROM syscat.indexes
                WHERE tabschema = '{schema.upper()}' AND tabname = '{table.upper()}'
                ORDER BY indexname
            """
            stmt = ibm_db.exec_immediate(self.connection, query)
            indexes = []
            while ibm_db.fetch_row(stmt):
                index_name = ibm_db.result(stmt, 0)
                unique_rule = ibm_db.result(stmt, 1)
                if index_name:
                    indexes.append({
                        "name": index_name.strip(),
                        "unique": unique_rule == "U"
                    })
            ibm_db.free_stmt(stmt)
            return indexes
        except Exception as e:
            print(f"Error listing indexes: {str(e)}")
            return []
    
    def execute_query(self, query: str, params: Dict = None) -> List[Dict]:
        """Execute a query and return results as list of dicts."""
        try:
            stmt = ibm_db.exec_immediate(self.connection, query)
            results = []
            num_fields = ibm_db.num_fields(stmt)
            
            while ibm_db.fetch_row(stmt):
                row = {}
                for i in range(1, num_fields + 1):
                    field_name = ibm_db.field_name(stmt, i - 1)
                    field_value = ibm_db.result(stmt, i - 1)
                    row[field_name] = field_value
                results.append(row)
            
            ibm_db.free_stmt(stmt)
            return results
        except Exception as e:
            print(f"Error executing query: {str(e)}")
            return []

def build_db2_connection_string(host: str, port: int, database: str, username: str, password: str) -> str:
    """Build DB2 connection string."""
    return f"DATABASE={database};HOSTNAME={host};PORT={port};UID={username};PWD={password};"
