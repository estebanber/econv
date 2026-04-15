"""
Unit tests for encoding module.
"""

import unittest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from econv.conversions import encoding


class TestEncodingDetection(unittest.TestCase):
    """Test encoding detection."""
    
    def test_is_base64_valid(self):
        self.assertTrue(encoding.is_base64("aGVsbG8="))  # "hello"
        self.assertTrue(encoding.is_base64("YWJj"))  # "abc"
        self.assertTrue(encoding.is_base64("dGVzdA=="))  # "test"
    
    def test_is_base64_invalid(self):
        self.assertFalse(encoding.is_base64("hello"))  # Not base64
        self.assertFalse(encoding.is_base64("!!!"))  # Invalid characters
        self.assertFalse(encoding.is_base64(""))  # Empty
    
    def test_is_ascii(self):
        self.assertTrue(encoding.is_ascii("hello"))
        self.assertTrue(encoding.is_ascii("123"))
        self.assertTrue(encoding.is_ascii(""))
        self.assertFalse(encoding.is_ascii("hello 世界"))  # Non-ASCII
    
    def test_detect_encoding_base64(self):
        result = encoding.detect_encoding("aGVsbG8=")
        self.assertEqual(result, "base64")
    
    def test_detect_encoding_ascii(self):
        result = encoding.detect_encoding("hello")
        self.assertEqual(result, "ascii")


class TestEncodingConversions(unittest.TestCase):
    """Test encoding conversion functions."""
    
    def test_ascii_to_base64(self):
        result = encoding.ascii_to_base64("hello")
        self.assertEqual(result, "aGVsbG8=")
        
        result = encoding.ascii_to_base64("abc")
        self.assertEqual(result, "YWJj")
        
        result = encoding.ascii_to_base64("")
        self.assertEqual(result, "")
    
    def test_ascii_to_base64_non_ascii(self):
        with self.assertRaises(UnicodeEncodeError):
            encoding.ascii_to_base64("hello 世界")
    
    def test_base64_to_ascii(self):
        result = encoding.base64_to_ascii("aGVsbG8=")
        self.assertEqual(result, "hello")
        
        result = encoding.base64_to_ascii("YWJj")
        self.assertEqual(result, "abc")
        
        result = encoding.base64_to_ascii("")
        self.assertEqual(result, "")
    
    def test_base64_to_ascii_invalid(self):
        with self.assertRaises(ValueError):
            encoding.base64_to_ascii("!!!invalid")
    
    def test_encode_to_hex(self):
        result = encoding.encode_to_hex("hello")
        self.assertEqual(result, "68656c6c6f")
        
        result = encoding.encode_to_hex("abc")
        self.assertEqual(result, "616263")
    
    def test_decode_from_hex(self):
        result = encoding.decode_from_hex("68656c6c6f")
        self.assertEqual(result, "hello")
        
        result = encoding.decode_from_hex("0x616263")
        self.assertEqual(result, "abc")


class TestConvertEncoding(unittest.TestCase):
    """Test main conversion function."""
    
    def test_ascii_to_base64(self):
        result = encoding.convert_encoding("hello", "base64")
        self.assertEqual(result, "aGVsbG8=")
    
    def test_base64_to_ascii(self):
        result = encoding.convert_encoding("aGVsbG8=", "ascii")
        self.assertEqual(result, "hello")
    
    def test_same_encoding(self):
        # No conversion needed
        result = encoding.convert_encoding("hello", "ascii")
        self.assertEqual(result, "hello")
        
        result = encoding.convert_encoding("aGVsbG8=", "base64")
        self.assertEqual(result, "aGVsbG8=")
    
    def test_with_explicit_source(self):
        result = encoding.convert_encoding("hello", "base64", source_type="ascii")
        self.assertEqual(result, "aGVsbG8=")
    
    def test_invalid_conversion(self):
        with self.assertRaises(ValueError):
            encoding.convert_encoding("hello", "invalid_format")


class TestFormatFunctions(unittest.TestCase):
    """Test output formatting functions."""
    
    def test_format_encoding_output_plain(self):
        output = encoding.format_encoding_output(
            "hello",
            "aGVsbG8=",
            "ascii",
            "base64",
            json_format=False
        )
        self.assertIn("hello (ascii)", output)
        self.assertIn("aGVsbG8= (base64)", output)
    
    def test_format_encoding_output_json(self):
        import json
        output = encoding.format_encoding_output(
            "hello",
            "aGVsbG8=",
            "ascii",
            "base64",
            json_format=True
        )
        parsed = json.loads(output)
        self.assertEqual(parsed["original"], "hello")
        self.assertEqual(parsed["converted"], "aGVsbG8=")
        self.assertEqual(parsed["source_type"], "ascii")
        self.assertEqual(parsed["target_format"], "base64")


if __name__ == '__main__':
    unittest.main()