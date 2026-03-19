from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from ..repositories.logs_repo import LogsRepository
from ..repositories.analytics_repo import AnalyticsRepository
from ..repositories.catalog_repo import CatalogRepository
from ..schemas import LogEventCreate
from ..utils.parsing import extract_where_columns, extract_table_reference
from ..utils.security import mask_query_text
import numpy as np

class AnalyticsService:
    """Service for analytics and aggregations."""
    
    @staticmethod
    def get_top_tables(
        db: Session,
        conn_id: Optional[int] = None,
        start_ts: Optional[datetime] = None,
        end_ts: Optional[datetime] = None,
        limit: int = 20
    ) -> List[dict]:
        """Get top accessed tables with p95 duration."""
        top_tables = AnalyticsRepository.get_top_tables(
            db, conn_id=conn_id, start_ts=start_ts, end_ts=end_ts, limit=limit
        )
        
        # Calculate p95 duration for each table
        for table_info in top_tables:
            logs, _ = LogsRepository.query_logs(
                db,
                conn_id=table_info['conn_id'],
                schema=table_info['schema'],
                table=table_info['table'],
                start_ts=start_ts,
                end_ts=end_ts,
                limit=10000
            )
            if logs:
                durations = [log.duration_ms for log in logs if log.duration_ms is not None]
                if durations:
                    table_info['p95_duration_ms'] = float(np.percentile(durations, 95))
        
        return top_tables
    
    @staticmethod
    def get_unused_tables(
        db: Session,
        conn_id: int,
        since: datetime
    ) -> List[dict]:
        """Get tables not accessed since a given date."""
        all_tables = AnalyticsRepository.get_all_tables_with_stats(db, conn_id)
        unused = AnalyticsRepository.get_unused_tables_since(db, conn_id, since, all_tables)
        return unused
    
    @staticmethod
    def get_table_usage_time_series(
        db: Session,
        schema: str,
        table: str,
        conn_id: int,
        start_ts: datetime,
        end_ts: datetime,
        bucket: str = "hour"
    ) -> List[dict]:
        """Get table usage over time (bucketed)."""
        logs, _ = LogsRepository.query_logs(
            db,
            conn_id=conn_id,
            schema=schema,
            table=table,
            start_ts=start_ts,
            end_ts=end_ts,
            limit=100000
        )
        
        # Bucket by hour or day
        from ..utils.time import bucket_by_hour, bucket_by_day
        bucket_fn = bucket_by_hour if bucket == "hour" else bucket_by_day
        
        buckets = {}
        for log in logs:
            key = bucket_fn(log.ts)
            if key not in buckets:
                buckets[key] = {"ts": key, "accesses": 0, "users": set()}
            buckets[key]["accesses"] += 1
            if log.username:
                buckets[key]["users"].add(log.username)
        
        return [
            {
                "ts": b["ts"],
                "accesses": b["accesses"],
                "unique_users": len(b["users"])
            }
            for b in sorted(buckets.values(), key=lambda x: x["ts"])
        ]
    
    @staticmethod
    def get_users_for_table(
        db: Session,
        schema: str,
        table: str,
        conn_id: int,
        start_ts: Optional[datetime] = None,
        end_ts: Optional[datetime] = None
    ) -> List[dict]:
        """Get users who accessed a table."""
        return AnalyticsRepository.get_users_for_table(
            db, schema, table, conn_id, start_ts, end_ts
        )
    
    @staticmethod
    def get_user_access(
        db: Session,
        username: str,
        conn_id: int,
        start_ts: Optional[datetime] = None,
        end_ts: Optional[datetime] = None
    ) -> List[dict]:
        """Get tables accessed by a user."""
        return AnalyticsRepository.get_user_access(
            db, username, conn_id, start_ts, end_ts
        )
    
    @staticmethod
    def get_schema_summary(
        db: Session,
        schema: str,
        conn_id: int,
        start_ts: Optional[datetime] = None,
        end_ts: Optional[datetime] = None
    ) -> dict:
        """Get summary stats for a schema."""
        return AnalyticsRepository.get_schema_summary(
            db, schema, conn_id, start_ts, end_ts
        )
    
    @staticmethod
    def get_slow_queries(
        db: Session,
        schema: str,
        table: str,
        conn_id: int,
        limit: int = 20
    ) -> List[dict]:
        """Get slowest queries for a table."""
        return AnalyticsRepository.get_slow_queries(
            db, schema, table, conn_id, limit
        )
    
    @staticmethod
    def detect_anomalies(
        db: Session,
        conn_id: int,
        window_days: int = 14,
        z_threshold: float = 2.0
    ) -> List[dict]:
        """Detect anomalies in table access patterns using Z-score."""
        from ..utils.time import bucket_by_day
        
        logs, _ = LogsRepository.query_logs(db, conn_id=conn_id, limit=100000)
        
        # Group by day and table
        daily_table_hits = {}
        for log in logs:
            day = bucket_by_day(log.ts)
            key = (day, log.schema, log.table)
            if key not in daily_table_hits:
                daily_table_hits[key] = 0
            daily_table_hits[key] += 1
        
        anomalies = []
        
        # For each table, compute Z-score
        tables = {}
        for (day, schema, table), hits in daily_table_hits.items():
            key = (schema, table)
            if key not in tables:
                tables[key] = []
            tables[key].append({"day": day, "hits": hits})
        
        for (schema, table), daily_data in tables.items():
            daily_data = sorted(daily_data, key=lambda x: x["day"])
            hits = [d["hits"] for d in daily_data]
            
            if len(hits) > 1:
                mean = float(np.mean(hits))
                std = float(np.std(hits))
                
                if std > 0:
                    for i, duration in enumerate(hits):
                        zscore = (duration - mean) / std
                        if abs(zscore) >= z_threshold:
                            anomaly_type = "spike" if zscore > 0 else "drop"
                            anomalies.append({
                                "conn_id": conn_id,
                                "level": "table",
                                "scope_value": f"{schema}.{table}",
                                "day": daily_data[i]["day"],
                                "zscore": zscore,
                                "hits": duration,
                                "baseline_mean": mean,
                                "baseline_std": std,
                                "anomaly_type": anomaly_type
                            })
        
        return anomalies
