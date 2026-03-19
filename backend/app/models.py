from sqlalchemy import Column, Integer, String, DateTime, Float, JSON, Boolean, ForeignKey, Index, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class Connection(Base):
    """Database connection configuration."""
    __tablename__ = "connections"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, index=True)
    db_type = Column(String(50), index=True)  # 'postgres' or 'db2'
    host = Column(String(255))
    port = Column(Integer)
    database = Column(String(255))
    username = Column(String(255))
    password_encrypted = Column(Text)  # Fernet encrypted
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class SavedView(Base):
    """User-saved filters and views."""
    __tablename__ = "saved_views"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), index=True)
    filters_json = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class LogEvent(Base):
    """Raw log events from query logs."""
    __tablename__ = "logs"
    
    id = Column(Integer, primary_key=True, index=True)
    ts = Column(DateTime, index=True)
    conn_id = Column(Integer, ForeignKey("connections.id"), index=True)
    db_type = Column(String(50), index=True)
    database = Column(String(255), index=True)
    schema_name = Column("schema", String(255), index=True)
    table = Column(String(255), index=True)
    username = Column(String(255), index=True)
    operation = Column(String(50), index=True)
    duration_ms = Column(Float)
    rows = Column(Integer)
    query_text = Column(Text)  # Masked for security
    source = Column(String(50))  # 'pg_stat', 'upload', 'simulate'
    
    __table_args__ = (
        Index("idx_ts_conn", "ts", "conn_id"),
        Index("idx_schema_table", "schema", "table"),
        Index("idx_username_table", "username", "table"),
    )

class TableAggregate(Base):
    """Materialized aggregations for quick analytics."""
    __tablename__ = "table_aggregates"
    
    id = Column(Integer, primary_key=True, index=True)
    conn_id = Column(Integer, ForeignKey("connections.id"), index=True)
    schema = Column(String(255), index=True)
    table = Column(String(255), index=True)
    start_ts = Column(DateTime, index=True)
    end_ts = Column(DateTime, index=True)
    total_accesses = Column(Integer)
    unique_users = Column(Integer)
    p95_duration_ms = Column(Float)
    est_row_count = Column(Integer)
    last_access_ts = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

class UserTableAccess(Base):
    """User to table access mapping."""
    __tablename__ = "user_table_accesses"
    
    id = Column(Integer, primary_key=True, index=True)
    conn_id = Column(Integer, ForeignKey("connections.id"), index=True)
    username = Column(String(255), index=True)
    schema = Column(String(255), index=True)
    table = Column(String(255), index=True)
    accesses = Column(Integer, default=0)
    last_access_ts = Column(DateTime)
    
    __table_args__ = (
        Index("idx_user_table", "username", "table"),
    )

class Anomaly(Base):
    """Detected anomalies in table access patterns."""
    __tablename__ = "anomalies"
    
    id = Column(Integer, primary_key=True, index=True)
    conn_id = Column(Integer, ForeignKey("connections.id"), index=True)
    level = Column(String(50))  # 'table' or 'schema'
    scope_value = Column(String(255), index=True)  # schema or table name
    day = Column(DateTime, index=True)
    zscore = Column(Float)
    hits = Column(Integer)
    baseline_mean = Column(Float)
    baseline_std = Column(Float)
    anomaly_type = Column(String(50))  # 'spike' or 'drop'
    created_at = Column(DateTime, default=datetime.utcnow)
