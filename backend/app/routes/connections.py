from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..db import get_db
from ..schemas import (
    ConnectionCreate, ConnectionResponse, ConnectionTestRequest, ConnectionTestResponse
)
from ..services.connections_service import ConnectionService

router = APIRouter(prefix="/connections", tags=["connections"])

@router.post("/test", response_model=ConnectionTestResponse)
def test_connection(request: ConnectionTestRequest):
    """Test a database connection."""
    ok, message = ConnectionService.test_connection(
        request.db_type,
        request.host,
        request.port,
        request.database,
        request.username,
        request.password
    )
    return {"ok": ok, "message": message}

@router.post("/", response_model=ConnectionResponse)
def create_connection(connection: ConnectionCreate, db: Session = Depends(get_db)):
    """Create a new database connection."""
    response = ConnectionService.create_connection(db, connection)
    if not response:
        raise HTTPException(status_code=400, detail="Failed to create connection")
    return response

@router.get("/", response_model=List[ConnectionResponse])
def list_connections(db: Session = Depends(get_db)):
    """List all database connections."""
    return ConnectionService.get_all_connections(db)

@router.delete("/{connection_id}")
def delete_connection(connection_id: int, db: Session = Depends(get_db)):
    """Delete a database connection."""
    if ConnectionService.delete_connection(db, connection_id):
        return {"ok": True, "message": "Connection deleted"}
    raise HTTPException(status_code=404, detail="Connection not found")
