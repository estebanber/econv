"""
Unit tests for time module.
"""

import unittest
import time
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from econv.conversions import time as time_module


class TestTimestampDetection(unittest.TestCase):
    """Test timestamp detection and normalization."""
    
    def test_is_timestamp_seconds(self):
        # Timestamp in seconds (after 2001)
        ts_seconds = 1616161616  # March 19, 2021
        self.assertTrue(time_module.is_timestamp_seconds(ts_seconds))
        
        # Timestamp in milliseconds
        ts_millis = 1616161616000
        self.assertFalse(time_module.is_timestamp_seconds(ts_millis))
    
    def test_normalize_timestamp_seconds(self):
        ts_seconds = 1616161616
        normalized = time_module.normalize_timestamp(ts_seconds)
        self.assertEqual(normalized, ts_seconds)
    
    def test_normalize_timestamp_millis(self):
        ts_millis = 1616161616000
        normalized = time_module.normalize_timestamp(ts_millis)
        self.assertEqual(normalized, 1616161616)
    
    def test_parse_timestamp_input(self):
        # Test integer timestamp
        result = time_module.parse_timestamp_input("1616161616")
        self.assertEqual(result, 1616161616)
        
        # Test 'now'
        now = int(time.time())
        result = time_module.parse_timestamp_input("now")
        self.assertAlmostEqual(result, now, delta=2)
        
        # Test 'today'
        result = time_module.parse_timestamp_input("today")
        self.assertIsInstance(result, int)
        self.assertLessEqual(result, now)


class TestTimestampConversions(unittest.TestCase):
    """Test timestamp conversion functions."""
    
    def setUp(self):
        # Use a fixed timestamp for testing: March 19, 2021 14:00:00 UTC
        self.ts_seconds = 1616161616
        self.ts_millis = 1616161616000
    
    def test_timestamp_to_utc(self):
        result = time_module.timestamp_to_utc(self.ts_seconds, iso_format=False)
        self.assertIn("2021", result)
        self.assertIn("UTC", result)
    
    def test_timestamp_to_utc_iso(self):
        result = time_module.timestamp_to_utc(self.ts_seconds, iso_format=True)
        self.assertIn("2021", result)
        self.assertIn("T", result)  # ISO format has 'T'
    
    def test_timestamp_to_local(self):
        result = time_module.timestamp_to_local(self.ts_seconds, iso_format=False)
        self.assertIn("2021", result)
    
    def test_timestamp_to_local_iso(self):
        result = time_module.timestamp_to_local(self.ts_seconds, iso_format=True)
        self.assertIn("2021", result)
        self.assertIn("T", result)
    
    def test_diff_from_now_future(self):
        # Future timestamp (1 hour from now)
        future_ts = int(time.time()) + 3600
        diff_seconds, diff_readable = time_module.diff_from_now(future_ts)
        self.assertGreater(diff_seconds, 0)
        self.assertIn("in", diff_readable)
    
    def test_diff_from_now_past(self):
        # Past timestamp (1 hour ago)
        past_ts = int(time.time()) - 3600
        diff_seconds, diff_readable = time_module.diff_from_now(past_ts)
        self.assertLess(diff_seconds, 0)
        self.assertIn("ago", diff_readable)
    
    def test_diff_between(self):
        ts1 = 1616161616
        ts2 = 1616248016
        diff_seconds, diff_readable = time_module.diff_between(ts1, ts2)
        self.assertEqual(diff_seconds, 86400)  # 1 day difference
        self.assertIn("1 day", diff_readable)


class TestHumanReadableDuration(unittest.TestCase):
    """Test human-readable duration formatting."""
    
    def test_seconds_only(self):
        result = time_module.human_readable_duration(45)
        self.assertEqual(result, "45 seconds")
    
    def test_minutes_and_seconds(self):
        result = time_module.human_readable_duration(90)  # 1 minute 30 seconds
        self.assertEqual(result, "1 minute and 30 seconds")
    
    def test_hours_minutes_seconds(self):
        result = time_module.human_readable_duration(3661)  # 1 hour 1 minute 1 second
        self.assertIn("1 hour", result)
        self.assertIn("1 minute", result)
        self.assertIn("1 second", result)
    
    def test_days_hours(self):
        result = time_module.human_readable_duration(90000)  # 1 day 1 hour
        self.assertIn("1 day", result)
        self.assertIn("1 hour", result)
    
    def test_weeks(self):
        result = time_module.human_readable_duration(604800)  # 1 week
        self.assertEqual(result, "1 week")
    
    def test_years(self):
        result = time_module.human_readable_duration(31536000)  # 1 year
        self.assertEqual(result, "1 year")
    
    def test_zero(self):
        result = time_module.human_readable_duration(0)
        self.assertEqual(result, "0 seconds")


class TestFormatFunctions(unittest.TestCase):
    """Test output formatting functions."""
    
    def test_format_time_output_plain(self):
        output = time_module.format_time_output(
            "1616161616",
            "2021-03-19 14:00:00 UTC",
            "2021-03-19 15:00:00",
            -3600,
            "1 hour ago",
            json_format=False
        )
        self.assertIn("Original:", output)
        self.assertIn("UTC:", output)
        self.assertIn("Local:", output)
        self.assertIn("Diff:", output)
    
    def test_format_time_output_json(self):
        import json
        output = time_module.format_time_output(
            "1616161616",
            "2021-03-19 14:00:00 UTC",
            "2021-03-19 15:00:00",
            -3600,
            "1 hour ago",
            json_format=True
        )
        parsed = json.loads(output)
        self.assertEqual(parsed["original"], "1616161616")
        self.assertEqual(parsed["diff_seconds"], -3600)
    
    def test_format_diff_output_plain(self):
        output = time_module.format_diff_output(
            "1616161616",
            "1616248016",
            86400,
            "1 day",
            json_format=False
        )
        self.assertIn("Timestamp 1:", output)
        self.assertIn("Timestamp 2:", output)
        self.assertIn("Difference:", output)
        self.assertIn("1 day", output)


if __name__ == '__main__':
    unittest.main()