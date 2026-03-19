from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any

class DatabaseConnector(ABC):
    """Abstract base class for database connectors."""
    
    def __init__(self, connection_string: str):
        self.connection_string = connection_string
        self.connection = None
    
    @abstractmethod
    def connect(self) -> bool:
        """Establish connection to database."""
        pass
    
    @abstractmethod
    def disconnect(self):
        """Close database connection."""
        pass
    
    @abstractmethod
    def list_schemas(self) -> List[str]:
        """Get list of schemas, excluding system schemas."""
        pass
    
    @abstractmethod
    def list_tables(self, schema: str) -> List[str]:
        """Get list of tables in a schema."""
        pass
    
    @abstractmethod
    def get_row_estimate(self, schema: str, table: str) -> Optional[int]:
        """Get estimated row count for a table."""
        pass
    
    @abstractmethod
    def list_indexes(self, schema: str, table: str) -> List[Dict[str, Any]]:
        """Get list of indexes for a table."""
        pass
    
    @abstractmethod
    def execute_query(self, query: str, params: Dict = None) -> List[Dict]:
        """Execute a query and return results as list of dicts."""
        pass
