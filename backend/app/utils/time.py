from datetime import datetime, timedelta
from typing import Tuple

def parse_iso_range(start: str, end: str) -> Tuple[datetime, datetime]:
    """Parse ISO 8601 datetime strings to datetime objects."""
    start_dt = datetime.fromisoformat(start)
    end_dt = datetime.fromisoformat(end)
    return start_dt, end_dt

def get_preset_range(preset: str) -> Tuple[datetime, datetime]:
    """Get time range for common presets."""
    end = datetime.utcnow()
    
    if preset == "24h":
        start = end - timedelta(hours=24)
    elif preset == "7d":
        start = end - timedelta(days=7)
    elif preset == "30d":
        start = end - timedelta(days=30)
    elif preset == "90d":
        start = end - timedelta(days=90)
    else:
        start = end - timedelta(days=7)  # default to 7d
    
    return start, end

def bucket_by_hour(dt: datetime) -> datetime:
    """Bucket datetime to hour."""
    return dt.replace(minute=0, second=0, microsecond=0)

def bucket_by_day(dt: datetime) -> datetime:
    """Bucket datetime to day."""
    return dt.replace(hour=0, minute=0, second=0, microsecond=0)
