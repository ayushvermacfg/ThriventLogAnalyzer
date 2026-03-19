from sqlalchemy.orm import Session
from typing import Optional
from ..repositories.connections_repo import ConnectionRepository
from ..schemas import ConnectionCreate, ConnectionResponse
from ..connectors.postgres import PostgresConnector
from ..utils.security import decrypt_password

try:
    from ..connectors.db2 import DB2Connector, build_db2_connection_string
    DB2_AVAILABLE = True
except ImportError:
    DB2_AVAILABLE = False

class ConnectionService:
    """Service for managing database connections."""
    
    @staticmethod
    def test_connection(
        db_type: str,
        host: str,
        port: int,
        database: str,
        username: str,
        password: str
    ) -> tuple:
        """Test a database connection."""
        try:
            if db_type.lower() == "postgres":
                conn_str = f"postgresql://{username}:{password}@{host}:{port}/{database}"
                connector = PostgresConnector(conn_str)
            elif db_type.lower() == "db2":
                if not DB2_AVAILABLE:
                    return False, "DB2 support not available. Install IBM DB2 client libraries."
                conn_str = build_db2_connection_string(host, port, database, username, password)
                connector = DB2Connector(conn_str)
            else:
                return False, f"Unknown database type: {db_type}"
            
            if connector.connect():
                schemas = connector.list_schemas()
                connector.disconnect()
                return True, f"Connection successful. Found {len(schemas)} schemas."
            else:
                return False, "Connection failed."
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def create_connection(db: Session, connection: ConnectionCreate) -> Optional[ConnectionResponse]:
        """Create a new connection."""
        try:
            db_connection = ConnectionRepository.create(db, connection)
            return ConnectionResponse.from_orm(db_connection)
        except Exception as e:
            print(f"Error creating connection: {str(e)}")
            return None
    
    @staticmethod
    def get_all_connections(db: Session) -> list:
        """Get all connections."""
        connections = ConnectionRepository.get_all(db)
        return [ConnectionResponse.from_orm(c) for c in connections]
    
    @staticmethod
    def delete_connection(db: Session, connection_id: int) -> bool:
        """Delete a connection."""
        return ConnectionRepository.delete(db, connection_id)
    
    @staticmethod
    def get_connector(db: Session, connection_id: int):
        """Get an active connector for a connection."""
        connection = ConnectionRepository.get_by_id(db, connection_id)
        if not connection:
            return None
        
        password = decrypt_password(connection.password_encrypted)
        
        if connection.db_type.lower() == "postgres":
            conn_str = f"postgresql://{connection.username}:{password}@{connection.host}:{connection.port}/{connection.database}"
            connector = PostgresConnector(conn_str)
        elif connection.db_type.lower() == "db2":
            conn_str = build_db2_connection_string(
                connection.host,
                connection.port,
                connection.database,
                connection.username,
                password
            )
            connector = DB2Connector(conn_str)
        else:
            return None
        
        connector.connect()
        return connector
