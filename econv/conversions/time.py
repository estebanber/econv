"""
Time conversion functions for timestamps.
"""

import time
import datetime
import calendar
from typing import Tuple, Optional, Union
import json


def is_timestamp_seconds(ts: int) -> bool:
    """
    Detect if a timestamp is in seconds or milliseconds.
    
    Timestamps are considered milliseconds if they are larger than
    a threshold (typically > 1e12, which corresponds to dates after 2001).
    
    Args:
        ts: Timestamp value
        
    Returns:
        True if timestamp is in seconds, False if in milliseconds
    """
    # Common threshold: timestamps after Jan 1, 2001 in seconds is ~1e9
    # Timestamps in milliseconds would be ~1e12
    return ts < 1e12


def normalize_timestamp(ts: Union[int, float]) -> int:
    """
    Normalize timestamp to seconds.
    
    Args:
        ts: Timestamp in seconds or milliseconds
        
    Returns:
        Timestamp in seconds
    """
    if is_timestamp_seconds(int(ts)):
        return int(ts)
    else:
        return int(ts / 1000)


def timestamp_to_utc(
    ts: Union[int, float], 
    iso_format: bool = True
) -> str:
    """
    Convert timestamp to UTC time string.
    
    Args:
        ts: Timestamp (seconds or milliseconds)
        iso_format: If True, return ISO format, otherwise return readable format
        
    Returns:
        UTC time string
    """
    ts_seconds = normalize_timestamp(ts)
    dt = datetime.datetime.fromtimestamp(ts_seconds, datetime.timezone.utc)
    
    if iso_format:
        return dt.isoformat()
    else:
        return dt.strftime("%Y-%m-%d %H:%M:%S UTC")


def timestamp_to_local(
    ts: Union[int, float], 
    iso_format: bool = True
) -> str:
    """
    Convert timestamp to local time string.
    
    Args:
        ts: Timestamp (seconds or milliseconds)
        iso_format: If True, return ISO format, otherwise return readable format
        
    Returns:
        Local time string
    """
    ts_seconds = normalize_timestamp(ts)
    dt = datetime.datetime.fromtimestamp(ts_seconds)
    
    if iso_format:
        return dt.isoformat()
    else:
        return dt.strftime("%Y-%m-%d %H:%M:%S")


def diff_from_now(ts: Union[int, float]) -> Tuple[int, str]:
    """
    Calculate difference between timestamp and now.
    
    Args:
        ts: Timestamp (seconds or milliseconds)
        
    Returns:
        Tuple of (diff_seconds, human_readable_string)
    """
    ts_seconds = normalize_timestamp(ts)
    now_seconds = int(time.time())
    diff = ts_seconds - now_seconds
    
    readable = human_readable_duration(abs(diff))
    if diff < 0:
        readable = f"{readable} ago"
    elif diff > 0:
        readable = f"in {readable}"
    else:
        readable = "now"
    
    return diff, readable


def diff_between(
    ts1: Union[int, float], 
    ts2: Union[int, float]
) -> Tuple[int, str]:
    """
    Calculate difference between two timestamps.
    
    Args:
        ts1: First timestamp (seconds or milliseconds)
        ts2: Second timestamp (seconds or milliseconds)
        
    Returns:
        Tuple of (diff_seconds, human_readable_string)
    """
    ts1_seconds = normalize_timestamp(ts1)
    ts2_seconds = normalize_timestamp(ts2)
    diff = ts2_seconds - ts1_seconds
    
    readable = human_readable_duration(abs(diff))
    if diff < 0:
        readable = f"-{readable}"
    
    return diff, readable


def human_readable_duration(seconds: int) -> str:
    """
    Convert seconds to human-readable duration string.
    
    Args:
        seconds: Duration in seconds
        
    Returns:
        Human-readable string like "2 days, 3 hours, 5 minutes"
    """
    if seconds < 0:
        raise ValueError("Seconds must be non-negative")
    
    # Define time units
    intervals = [
        ('years', 31536000),
        ('weeks', 604800),
        ('days', 86400),
        ('hours', 3600),
        ('minutes', 60),
        ('seconds', 1)
    ]
    
    result = []
    for name, count in intervals:
        if seconds >= count:
            value = seconds // count
            seconds %= count
            if value == 1:
                name = name.rstrip('s')  # Remove 's' for singular
            result.append(f"{value} {name}")
    
    if not result:
        return "0 seconds"
    
    # Join with commas and 'and' before last item
    if len(result) == 1:
        return result[0]
    elif len(result) == 2:
        return f"{result[0]} and {result[1]}"
    else:
        return ', '.join(result[:-1]) + f", and {result[-1]}"


def parse_timestamp_input(input_str: str) -> Union[int, float]:
    """
    Parse timestamp input string.
    
    Accepts:
    - Integer timestamp (seconds or milliseconds)
    - 'now' for current time
    - 'today' for start of today (midnight)
    
    Args:
        input_str: Input string
        
    Returns:
        Timestamp in seconds
        
    Raises:
        ValueError: If input cannot be parsed
    """
    input_str = input_str.strip().lower()
    
    if input_str == 'now':
        return int(time.time())
    elif input_str == 'today':
        now = datetime.datetime.now()
        today = datetime.datetime(now.year, now.month, now.day)
        return int(today.timestamp())
    else:
        try:
            # Try as integer
            return int(input_str)
        except ValueError:
            # Try as float
            try:
                return float(input_str)
            except ValueError:
                raise ValueError(f"Cannot parse '{input_str}' as a timestamp")


def format_time_output(
    original: str,
    utc_str: str,
    local_str: str,
    diff_seconds: int,
    diff_readable: str,
    json_format: bool = False
) -> str:
    """
    Format timestamp conversion output.
    
    Args:
        original: Original timestamp string
        utc_str: UTC time string
        local_str: Local time string
        diff_seconds: Difference from now in seconds
        diff_readable: Human-readable difference
        json_format: If True, return JSON format
        
    Returns:
        Formatted output string
    """
    if json_format:
        return json.dumps({
            "original": original,
            "utc": utc_str,
            "local": local_str,
            "diff_seconds": diff_seconds,
            "diff_readable": diff_readable
        }, indent=2)
    else:
        lines = [
            f"Original: {original}",
            f"UTC:      {utc_str}",
            f"Local:    {local_str}",
            f"Diff:     {diff_readable} ({diff_seconds} seconds)"
        ]
        return '\n'.join(lines)


def format_diff_output(
    ts1_str: str,
    ts2_str: str,
    diff_seconds: int,
    diff_readable: str,
    json_format: bool = False
) -> str:
    """
    Format timestamp difference output.
    
    Args:
        ts1_str: First timestamp string
        ts2_str: Second timestamp string
        diff_seconds: Difference in seconds
        diff_readable: Human-readable difference
        json_format: If True, return JSON format
        
    Returns:
        Formatted output string
    """
    if json_format:
        return json.dumps({
            "timestamp1": ts1_str,
            "timestamp2": ts2_str,
            "diff_seconds": diff_seconds,
            "diff_readable": diff_readable
        }, indent=2)
    else:
        lines = [
            f"Timestamp 1: {ts1_str}",
            f"Timestamp 2: {ts2_str}",
            f"Difference:  {diff_readable} ({diff_seconds} seconds)"
        ]
        return '\n'.join(lines)