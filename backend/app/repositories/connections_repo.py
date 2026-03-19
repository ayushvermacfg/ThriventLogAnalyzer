from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from datetime import datetime
from typing import List, Optional
from ..models import Connection
from ..schemas import ConnectionCreate
from ..utils.security import encrypt_password, decrypt_password

class ConnectionRepository:
    """Repository for managing database connections."""
    
    @staticmethod
    def create(db: Session, connection: ConnectionCreate) -> Connection:
        """Create a new connection record."""
        db_connection = Connection(
            name=connection.name,
            db_type=connection.db_type,
            host=connection.host,
            port=connection.port,
            database=connection.database,
            username=connection.username,
            password_encrypted=encrypt_password(connection.password)
        )
        db.add(db_connection)
        db.commit()
        db.refresh(db_connection)
        return db_connection
    
    @staticmethod
    def get_by_id(db: Session, connection_id: int) -> Optional[Connection]:
        """Get connection by ID."""
        return db.query(Connection).filter(Connection.id == connection_id).first()
    
    @staticmethod
    def get_all(db: Session) -> List[Connection]:
        """Get all connections."""
        return db.query(Connection).all()
    
    @staticmethod
    def delete(db: Session, connection_id: int) -> bool:
        """Delete connection by ID."""
        connection = ConnectionRepository.get_by_id(db, connection_id)
        if connection:
            db.delete(connection)
            db.commit()
            return True
        return False
    
    @staticmethod
    def get_decrypted_password(db: Session, connection_id: int) -> Optional[str]:
        """Get decrypted password for a connection."""
        connection = ConnectionRepository.get_by_id(db, connection_id)
        if connection:
            return decrypt_password(connection.password_encrypted)
        return None
