import random
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from ..models import LogEvent
from ..repositories.logs_repo import LogsRepository

# Sample data
SCHEMAS = ["analytics", "sales", "product", "customer", "inventory", "payments", "orders", "reporting", "archive", "staging"]
TABLES_BY_SCHEMA = {
    "analytics": ["user_behavior", "page_views", "events", "funnels"],
    "sales": ["orders", "order_items", "customers", "invoices"],
    "product": ["products", "categories", "inventory", "pricing"],
    "customer": ["users", "accounts", "preferences", "addresses"],
    "inventory": ["stock", "warehouses", "locations", "transfers"],
    "payments": ["transactions", "invoices", "receipts", "refunds"],
    "orders": ["order_master", "order_detail", "shipments", "tracking"],
    "reporting": ["daily_sales", "monthly_summary", "quarterly_results", "annual_totals"],
    "archive": ["old_logs", "historical_data", "backups", "archives"],
    "staging": ["temp_users", "staging_orders", "load_buffer", "working_table"]
}

USERS = [
    "john.smith", "jane.doe", "bob.wilson", "alice.johnson", "charlie.brown",
    "diana.prince", "evan.davis", "fiona.green", "george.harris", "helen.jackson",
    "iris.king", "jack.lee", "kara.miller", "liam.martinez", "mia.nelson",
    "noah.parker", "olivia.quinn", "peter.robinson", "quinn.smith", "rachel.taylor",
    "sam.thomas", "tina.thompson", "uma.turner", "victor.walker", "wendy.white",
    "xander.young", "yvonne.zhou", "zoe.anderson", "admin", "readonly_user"
]

OPERATIONS = ["SELECT", "INSERT", "UPDATE", "DELETE", "JOIN", "UNION", "AGGREGATE"]

def generate_sample_logs(db: Session, num_events: int = 5000):
    """Generate sample log events."""
    logs = []
    now = datetime.utcnow()
    
    for _ in range(num_events):
        # Random time in last 30 days
        days_ago = random.randint(0, 29)
        hours_ago = random.randint(0, 23)
        ts = now - timedelta(days=days_ago, hours=hours_ago, minutes=random.randint(0, 59))
        
        # Random schema and table
        schema = random.choice(SCHEMAS)
        table = random.choice(TABLES_BY_SCHEMA.get(schema, ["unknown"]))
        
        # Simulated database connection (using ID 1 for demo)
        conn_id = 1
        
        # Random user and operation
        username = random.choice(USERS)
        operation = random.choice(OPERATIONS)
        
        # Simulate realistic durations (most fast, some slow)
        if random.random() < 0.9:
            duration_ms = random.uniform(10, 500)
        else:
            duration_ms = random.uniform(500, 5000)  # 10% slow queries
        
        # Simulated rows affected
        rows = random.randint(0, 100000) if operation in ["SELECT", "INSERT", "UPDATE"] else 0
        
        query_text = f"{operation} FROM {schema}.{table} WHERE user_id = {random.randint(1, 10000)}"
        
        log = LogEvent(
            ts=ts,
            conn_id=conn_id,
            db_type="postgres",
            database="logdb",
            schema_name=schema,
            table=table,
            username=username,
            operation=operation,
            duration_ms=duration_ms,
            rows=rows,
            query_text=query_text,
            source="simulate"
        )
        logs.append(log)
    
    db.add_all(logs)
    db.commit()
    return len(logs)

def generate_sample_logs_for_connection(db: Session, conn_id: int, num_events: int = 1000):
    """Generate sample logs for a specific connection using actual schemas/tables."""
    from ..repositories.connections_repo import ConnectionRepository
    from ..services.catalog_service import CatalogService
    
    print(f"[DEBUG] Starting log generation for conn_id={conn_id}, num_events={num_events}")
    
    connection = ConnectionRepository.get_by_id(db, conn_id)
    if not connection:
        print(f"[ERROR] Connection {conn_id} not found")
        return 0
    
    print(f"[DEBUG] Found connection: {connection.name} ({connection.db_type})")
    
    schema_tables = {}
    try:
        # Fetch actual schemas from the connection
        print(f"[DEBUG] Fetching schemas...")
        schemas = CatalogService.get_schemas(db, conn_id)
        print(f"[DEBUG] Found schemas: {schemas}")
        
        if not schemas:
            schemas = ["public"]
        
        # Filter out system schemas
        user_schemas = [s for s in schemas if not s.startswith('pg_') and s not in ['information_schema', 'template1', 'pg_toast']]
        if not user_schemas:
            user_schemas = schemas[:3]
        
        print(f"[DEBUG] Filtered user schemas: {user_schemas}")
        
        # Fetch tables for each schema
        for schema in user_schemas[:5]:
            try:
                print(f"[DEBUG] Fetching tables for schema: {schema}")
                tables = CatalogService.get_tables(db, conn_id, schema)
                if tables:
                    schema_tables[schema] = tables
                    print(f"[DEBUG] Found {len(tables)} tables in {schema}")
            except Exception as e:
                print(f"[DEBUG] Error fetching tables for {schema}: {str(e)}")
                pass
        
        if not schema_tables:
            print(f"[DEBUG] No actual tables found, using fallback")
            schema_tables = {
                "public": ["my_table", "users", "orders", "products"],
                "staging": ["temp_data", "load_buffer"]
            }
    except Exception as e:
        print(f"[ERROR] Exception in catalog service: {str(e)}")
        schema_tables = {
            "public": ["my_table", "users", "orders", "products"],
            "staging": ["temp_data", "load_buffer"],
            "analytics": ["events", "metrics"]
        }
    
    print(f"[DEBUG] Using schema_tables: {schema_tables}")
    
    logs = []
    now = datetime.utcnow()
    
    for i in range(num_events):
        days_ago = random.randint(0, 29)
        hours_ago = random.randint(0, 23)
        ts = now - timedelta(days=days_ago, hours=hours_ago, minutes=random.randint(0, 59))
        
        # Use actual schemas/tables from connection
        schema = random.choice(list(schema_tables.keys()))
        table = random.choice(schema_tables.get(schema, ["unknown"]))
        username = random.choice(USERS)
        operation = random.choice(OPERATIONS)
        
        if random.random() < 0.9:
            duration_ms = random.uniform(10, 500)
        else:
            duration_ms = random.uniform(500, 5000)
        
        rows = random.randint(0, 100000) if operation in ["SELECT", "INSERT", "UPDATE"] else 0
        query_text = f"{operation} FROM {schema}.{table} WHERE user_id = {random.randint(1, 10000)}"
        
        log = LogEvent(
            ts=ts,
            conn_id=conn_id,
            db_type=connection.db_type,
            database=connection.database,
            schema_name=schema,
            table=table,
            username=username,
            operation=operation,
            duration_ms=duration_ms,
            rows=rows,
            query_text=query_text,
            source="simulate"
        )
        logs.append(log)
    
    print(f"[DEBUG] Created {len(logs)} log objects, committing to database...")
    try:
        db.add_all(logs)
        db.commit()
        print(f"[DEBUG] Successfully committed {len(logs)} logs to database")
    except Exception as e:
        print(f"[ERROR] Error committing logs: {str(e)}")
        db.rollback()
        raise
    
    return len(logs)
