from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from ..db import get_db
from ..schemas import TableInfo
from ..services.catalog_service import CatalogService

router = APIRouter(prefix="/catalog", tags=["catalog"])

@router.get("/schemas")
def get_schemas(conn_id: int, db: Session = Depends(get_db)):
    """Get schemas for a connection."""
    schemas = CatalogService.get_schemas(db, conn_id)
    return {"schemas": schemas}

@router.get("/tables")
def get_tables(conn_id: int, schema: str = Query(...), db: Session = Depends(get_db)):
    """Get tables in a schema."""
    tables = CatalogService.get_tables(db, conn_id, schema)
    return {"tables": tables}

@router.get("/table/row-estimate")
def get_row_estimate(
    conn_id: int,
    schema: str = Query(...),
    table: str = Query(...),
    db: Session = Depends(get_db)
):
    """Get row estimate for a table."""
    estimate = CatalogService.get_row_estimate(db, conn_id, schema, table)
    return {"row_estimate": estimate}

@router.get("/indexes")
def get_indexes(
    conn_id: int,
    schema: str = Query(...),
    table: str = Query(...),
    db: Session = Depends(get_db)
):
    """Get indexes for a table."""
    indexes = CatalogService.get_indexes(db, conn_id, schema, table)
    return {"indexes": indexes}

@router.get("/hints/indexes")
def get_index_hints(
    conn_id: int,
    schema: str = Query(...),
    table: str = Query(...),
    db: Session = Depends(get_db)
):
    """Get index suggestions for a table."""
    hints = CatalogService.suggest_indexes(db, conn_id, schema, table)
    return {"hints": hints}
