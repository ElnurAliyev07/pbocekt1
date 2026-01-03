from datetime import datetime, date, time
from django.utils import timezone
import decimal

def serialize_datetime(data):
    """
    Recursively go through the data and convert all datetime objects to ISO format strings
    so they can be JSON serialized.
    
    Args:
        data: The data to convert (can be a dict, list, or a simple value)
        
    Returns:
        The converted data with all datetime objects as strings
    """
    if isinstance(data, dict):
        return {key: serialize_datetime(value) for key, value in data.items()}
    elif isinstance(data, (list, tuple)):
        return [serialize_datetime(item) for item in data]
    elif isinstance(data, datetime):
        if timezone.is_aware(data):
            return data.isoformat()
        return timezone.make_aware(data).isoformat()
    elif isinstance(data, date):
        return data.isoformat()
    elif isinstance(data, time):
        return data.isoformat()
    elif isinstance(data, decimal.Decimal):
        return float(data)
    else:
        return data