"""Repository for user access analytics."""
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_
from typing import List, Dict, Optional, Tuple
from ..models import LogEvent

class AccessRepository:
    """Repository for analyzing user access patterns."""
    
    @staticmethod
    def get_users_for_table(db: Session, conn_id: int, schema: str, table: str) -> List[Dict]:
        """Get list of users who accessed a table with their stats."""
        try:
            results = db.query(
                LogEvent.username,
                func.count(LogEvent.id).label('access_count'),
                func.min(LogEvent.ts).label('first_access'),
                func.max(LogEvent.ts).label('last_access'),
                func.count(func.distinct(LogEvent.operation)).label('operations_count')
            ).filter(
                and_(
                    LogEvent.conn_id == conn_id,
                    LogEvent.schema_name == schema,
                    LogEvent.table == table
                )
            ).group_by(LogEvent.username).order_by(desc(func.count(LogEvent.id))).all()
            
            return [
                {
                    'username': r[0],
                    'access_count': r[1],
                    'first_access': r[2].isoformat() if r[2] else None,
                    'last_access': r[3].isoformat() if r[3] else None,
                    'operations_count': r[4]
                }
                for r in results
            ]
        except Exception as e:
            print(f"[ERROR] Error getting users for table: {str(e)}")
            return []
    
    @staticmethod
    def get_table_access_summary(db: Session, conn_id: int, schema: str, table: str) -> Dict:
        """Get comprehensive access summary for a table."""
        try:
            # Total accesses
            total_accesses = db.query(LogEvent).filter(
                and_(
                    LogEvent.conn_id == conn_id,
                    LogEvent.schema_name == schema,
                    LogEvent.table == table
                )
            ).count()
            
            # Unique users
            unique_users = db.query(func.count(func.distinct(LogEvent.username))).filter(
                and_(
                    LogEvent.conn_id == conn_id,
                    LogEvent.schema_name == schema,
                    LogEvent.table == table
                )
            ).scalar() or 0
            
            # Operation breakdown
            operations = db.query(
                LogEvent.operation,
                func.count(LogEvent.id).label('count')
            ).filter(
                and_(
                    LogEvent.conn_id == conn_id,
                    LogEvent.schema_name == schema,
                    LogEvent.table == table
                )
            ).group_by(LogEvent.operation).all()
            
            # Most active user
            most_active = db.query(
                LogEvent.username,
                func.count(LogEvent.id).label('count')
            ).filter(
                and_(
                    LogEvent.conn_id == conn_id,
                    LogEvent.schema_name == schema,
                    LogEvent.table == table
                )
            ).group_by(LogEvent.username).order_by(desc(func.count(LogEvent.id))).first()
            
            return {
                'total_accesses': total_accesses,
                'unique_users': unique_users,
                'operations': [
                    {'operation': op, 'count': count}
                    for op, count in operations
                ],
                'most_active_user': most_active[0] if most_active else None,
                'most_active_count': most_active[1] if most_active else 0
            }
        except Exception as e:
            print(f"[ERROR] Error getting access summary: {str(e)}")
            return {
                'total_accesses': 0,
                'unique_users': 0,
                'operations': [],
                'most_active_user': None,
                'most_active_count': 0
            }
    
    @staticmethod
    def get_table_access_by_schema(db: Session, conn_id: int, schema: str) -> List[Dict]:
        """Get access stats for all tables in a schema."""
        try:
            results = db.query(
                LogEvent.table,
                func.count(LogEvent.id).label('access_count'),
                func.count(func.distinct(LogEvent.username)).label('unique_users')
            ).filter(
                and_(
                    LogEvent.conn_id == conn_id,
                    LogEvent.schema_name == schema
                )
            ).group_by(LogEvent.table).order_by(desc(func.count(LogEvent.id))).all()
            
            return [
                {
                    'table': r[0],
                    'access_count': r[1],
                    'unique_users': r[2]
                }
                for r in results
            ]
        except Exception as e:
            print(f"[ERROR] Error getting schema access stats: {str(e)}")
            return []
