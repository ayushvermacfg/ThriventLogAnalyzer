"""Ingest real data from user's actual database tables."""
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from ..models import LogEvent
from ..repositories.connections_repo import ConnectionRepository
from ..services.catalog_service import CatalogService
from ..utils.security import decrypt_password

def ingest_real_table_data(db: Session, conn_id: int, schema: str, table: str) -> int:
    """
    Ingest real data from a user's actual table as log events.
    Fetches actual table data and creates log entries from it.
    """
    print(f"[INFO] Starting real data ingestion from {schema}.{table}")
    
    connection = ConnectionRepository.get_by_id(db, conn_id)
    if not connection:
        print(f"[ERROR] Connection {conn_id} not found")
        return 0
    
    try:
        # Decrypt password
        password = decrypt_password(connection.password_encrypted)
        
        # Build connection string from components
        if connection.db_type == "postgres":
            from ..connectors.postgres import PostgresConnector
            conn_string = f"postgresql://{connection.username}:{password}@{connection.host}:{connection.port}/{connection.database}"
            connector = PostgresConnector(conn_string)
            if not connector.connect():
                print(f"[ERROR] Failed to connect to PostgreSQL")
                return 0
        elif connection.db_type == "db2":
            try:
                from ..connectors.db2 import DB2Connector
                # DB2 connection string format
                conn_string = f"DRIVER={{IBM i Access ODBC Driver 64-bit}};SYSTEM={connection.host};UID={connection.username};PWD={password};DATABASE={connection.database}"
                connector = DB2Connector(conn_string)
                if not connector.connect():
                    print(f"[ERROR] Failed to connect to DB2")
                    return 0
            except ImportError as e:
                print(f"[ERROR] DB2 connector not available: {str(e)}")
                return 0
        else:
            print(f"[ERROR] Unsupported database type: {connection.db_type}")
            return 0
        
        # Fetch actual data from the table
        print(f"[INFO] Fetching data from {schema}.{table}...")
        query = f"SELECT * FROM {schema}.{table} LIMIT 1000"
        results = connector.execute_query(query)
        connector.disconnect()
        
        if not results:
            print(f"[WARNING] No data found in {schema}.{table}")
            return 0
        
        print(f"[INFO] Found {len(results)} rows in {schema}.{table}")
        
        # Create log entries from actual data
        logs = []
        now = datetime.utcnow()
        
        for i, row in enumerate(results):
            # Create a timestamp spread over the last 30 days
            days_ago = (i * 30) // max(len(results), 1)  # Spread across 30 days
            ts = now - timedelta(days=min(days_ago, 29))
            
            # Convert row to dict if needed
            row_dict = dict(row) if hasattr(row, 'keys') else row
            
            # Extract/infer values from the actual data
            log_data = {
                'ts': ts,
                'conn_id': conn_id,
                'db_type': connection.db_type,
                'database': connection.database,
                'schema_name': schema,
                'table': table,
                'username': 'data_import',  # Mark as imported real data
                'operation': 'SELECT',  # Inferred operation
                'duration_ms': 50.0,  # Default duration
                'rows': 1,  # One row per log entry
                'query_text': f"SELECT * FROM {schema}.{table} -- row {i+1}",
                'source': 'real_data'  # Mark as real data
            }
            
            # Include actual column values in query text for traceability
            col_values = ', '.join([f"{k}={v}" for k, v in list(row_dict.items())[:3]])
            log_data['query_text'] = f"SELECT * FROM {schema}.{table} WHERE {col_values} -- row {i+1}"
            
            log = LogEvent(**log_data)
            logs.append(log)
        
        # Commit logs to database
        print(f"[INFO] Committing {len(logs)} real data logs to database...")
        db.add_all(logs)
        db.commit()
        print(f"[INFO] Successfully ingested {len(logs)} real data logs")
        
        return len(logs)
        
    except Exception as e:
        print(f"[ERROR] Error ingesting real data: {str(e)}")
        import traceback
        traceback.print_exc()
        db.rollback()
        raise


def ingest_all_tables_real_data(db: Session, conn_id: int) -> int:
    """
    Ingest real data from all user tables in a connection.
    """
    print(f"[INFO] Starting ingestion of all tables for connection {conn_id}")
    
    connection = ConnectionRepository.get_by_id(db, conn_id)
    if not connection:
        return 0
    
    try:
        # Get all schemas
        schemas = CatalogService.get_schemas(db, conn_id)
        user_schemas = [s for s in schemas if not s.startswith('pg_') and s not in ['information_schema', 'template1', 'pg_toast']]
        
        total_logs = 0
        
        for schema in user_schemas[:5]:  # Limit to first 5 schemas
            try:
                # Get tables in schema
                tables = CatalogService.get_tables(db, conn_id, schema)
                
                for table in tables[:10]:  # Limit to first 10 tables per schema
                    try:
                        count = ingest_real_table_data(db, conn_id, schema, table)
                        total_logs += count
                    except Exception as e:
                        print(f"[WARNING] Failed to ingest {schema}.{table}: {str(e)}")
                        continue
                        
            except Exception as e:
                print(f"[WARNING] Failed to process schema {schema}: {str(e)}")
                continue
        
        print(f"[INFO] Total real data logs ingested: {total_logs}")
        return total_logs
        
    except Exception as e:
        print(f"[ERROR] Error in bulk ingestion: {str(e)}")
        return 0

