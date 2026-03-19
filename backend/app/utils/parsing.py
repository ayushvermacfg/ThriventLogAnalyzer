import re
from typing import List, Set

def extract_where_columns(query_text: str) -> List[str]:
    """
    Extract column names from WHERE clause.
    This is a naive implementation for common SQL patterns.
    """
    if not query_text or "WHERE" not in query_text.upper():
        return []
    
    columns = []
    
    # Match patterns like: WHERE column_name = or WHERE column_name IN or WHERE column_name LIKE
    pattern = r'WHERE\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*[=><]'
    matches = re.findall(pattern, query_text, re.IGNORECASE)
    columns.extend(matches)
    
    # Also match AND/OR patterns
    pattern = r'(AND|OR)\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*[=><]'
    matches = re.findall(pattern, query_text, re.IGNORECASE)
    columns.extend([m[1] for m in matches])
    
    # Remove duplicates and return
    return list(set(columns))

def normalize_identifier(identifier: str, is_db2: bool = False) -> str:
    """
    Normalize SQL identifier (schema/table/column name).
    DB2 typically uses uppercase; Postgres uses lowercase.
    """
    if is_db2:
        return identifier.upper()
    return identifier.lower()

def extract_table_reference(query_text: str) -> tuple:
    """
    Extract schema and table name from a simple query.
    Returns (schema, table) tuple. Very basic parsing.
    """
    # Match: FROM [schema.]table
    pattern = r'FROM\s+(?:([a-zA-Z_][a-zA-Z0-9_]*)\.)?([a-zA-Z_][a-zA-Z0-9_]*)'
    match = re.search(pattern, query_text, re.IGNORECASE)
    if match:
        schema = match.group(1)
        table = match.group(2)
        return (schema, table)
    return (None, None)
