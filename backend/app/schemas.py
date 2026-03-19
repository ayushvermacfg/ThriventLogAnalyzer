from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import datetime

# Connection schemas
class ConnectionBase(BaseModel):
    name: str
    db_type: str  # 'postgres' or 'db2'
    host: str
    port: int
    database: str
    username: str

class ConnectionCreate(ConnectionBase):
    password: str

class ConnectionUpdate(BaseModel):
    name: Optional[str] = None
    password: Optional[str] = None

class ConnectionResponse(ConnectionBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class ConnectionTestRequest(BaseModel):
    name: str
    db_type: str
    host: str
    port: int
    database: str
    username: str
    password: str

class ConnectionTestResponse(BaseModel):
    ok: bool
    message: str

# SavedView schemas
class SavedViewCreate(BaseModel):
    name: str
    filters_json: dict

class SavedViewResponse(BaseModel):
    id: int
    name: str
    filters_json: dict
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Log event schemas
class LogEventCreate(BaseModel):
    ts: datetime
    conn_id: int
    db_type: str
    database: str
    schema_name: str
    table: str
    username: str
    operation: str
    duration_ms: float
    rows: Optional[int] = None
    query_text: str
    source: str = "upload"

class LogEventResponse(BaseModel):
    id: int
    ts: datetime
    conn_id: int
    db_type: str
    database: str
    schema_name: str
    table: str
    username: str
    operation: str
    duration_ms: float
    rows: Optional[int]
    query_text: str
    source: str
    
    class Config:
        from_attributes = True

class LogIngestRequest(BaseModel):
    conn_id: int
    records: List[dict]

# Analytics schemas
class TableMetrics(BaseModel):
    conn_id: int
    schema_name: str
    table: str
    total_accesses: int
    unique_users: int
    p95_duration_ms: Optional[float]
    est_row_count: Optional[int]
    last_access_ts: Optional[datetime]

class SchemaMetrics(BaseModel):
    conn_id: int
    schema_name: str
    total_accesses: int
    unique_users: int
    num_tables: int

class UserTableMapping(BaseModel):
    username: str
    schema_name: str
    table: str
    accesses: int
    last_access_ts: Optional[datetime]

class AnomalyResponse(BaseModel):
    id: int
    conn_id: int
    level: str
    scope_value: str
    day: datetime
    zscore: float
    hits: int
    baseline_mean: float
    baseline_std: float
    anomaly_type: str
    
    class Config:
        from_attributes = True

class IndexHint(BaseModel):
    column: str
    frequency: float
    suggestion: str

# Catalog schemas
class SchemaInfo(BaseModel):
    name: str

class TableInfo(BaseModel):
    schema_name: str
    name: str
    row_estimate: Optional[int]
    indexes: List[str] = []

class IndexInfo(BaseModel):
    name: str
    columns: List[str]
    is_unique: bool

# Health check
class HealthResponse(BaseModel):
    status: str
    timestamp: datetime

# Pagination helper
class PaginationParams(BaseModel):
    page: int = 1
    limit: int = 50
    
    @property
    def skip(self) -> int:
        return (self.page - 1) * self.limit

class LogQuery(BaseModel):
    conn_id: Optional[int] = None
    schema_name: Optional[str] = None
    table: Optional[str] = None
    username: Optional[str] = None
    operation: Optional[str] = None
    start_ts: Optional[datetime] = None
    end_ts: Optional[datetime] = None
    page: int = 1
    limit: int = 50
    
    @property
    def skip(self) -> int:
        return (self.page - 1) * self.limit
