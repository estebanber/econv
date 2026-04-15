"""
Unit tests for numbers module.
"""

import unittest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from econv.conversions import numbers


class TestNumberDetection(unittest.TestCase):
    """Test number type detection."""
    
    def test_detect_integer(self):
        value, type_name = numbers.detect_number_type("255")
        self.assertEqual(value, 255)
        self.assertEqual(type_name, 'int')
    
    def test_detect_negative_integer(self):
        value, type_name = numbers.detect_number_type("-42")
        self.assertEqual(value, -42)
        self.assertEqual(type_name, 'int')
    
    def test_detect_float(self):
        value, type_name = numbers.detect_number_type("3.14")
        self.assertAlmostEqual(value, 3.14)
        self.assertEqual(type_name, 'float')
    
    def test_detect_hex(self):
        value, type_name = numbers.detect_number_type("0xff")
        self.assertEqual(value, 255)
        self.assertEqual(type_name, 'hex')
    
    def test_detect_hex_uppercase(self):
        value, type_name = numbers.detect_number_type("0XFF")
        self.assertEqual(value, 255)
        self.assertEqual(type_name, 'hex')
    
    def test_detect_binary(self):
        value, type_name = numbers.detect_number_type("0b1010")
        self.assertEqual(value, 10)
        self.assertEqual(type_name, 'bin')
    
    def test_detect_binary_uppercase(self):
        value, type_name = numbers.detect_number_type("0B1010")
        self.assertEqual(value, 10)
        self.assertEqual(type_name, 'bin')
    
    def test_detect_invalid(self):
        with self.assertRaises(ValueError):
            numbers.detect_number_type("not_a_number")
    
    def test_detect_float_with_exponent(self):
        value, type_name = numbers.detect_number_type("1.23e-4")
        self.assertAlmostEqual(value, 0.000123)
        self.assertEqual(type_name, 'float')


class TestNumberConversions(unittest.TestCase):
    """Test number conversion functions."""
    
    def test_int_to_hex(self):
        self.assertEqual(numbers.int_to_hex(255), "0xff")
        self.assertEqual(numbers.int_to_hex(0), "0x0")
        self.assertEqual(numbers.int_to_hex(-42), "-0x2a")
    
    def test_int_to_bin(self):
        self.assertEqual(numbers.int_to_bin(10), "0b1010")
        self.assertEqual(numbers.int_to_bin(0), "0b0")
        self.assertEqual(numbers.int_to_bin(-5), "-0b101")
    
    def test_int_to_dec(self):
        self.assertEqual(numbers.int_to_dec(255), "255")
        self.assertEqual(numbers.int_to_dec(-42), "-42")
    
    def test_hex_to_int(self):
        self.assertEqual(numbers.hex_to_int("0xff"), 255)
        self.assertEqual(numbers.hex_to_int("FF"), 255)
        self.assertEqual(numbers.hex_to_int("0x0"), 0)
    
    def test_bin_to_int(self):
        self.assertEqual(numbers.bin_to_int("0b1010"), 10)
        self.assertEqual(numbers.bin_to_int("1010"), 10)
        self.assertEqual(numbers.bin_to_int("0b0"), 0)
    
    def test_float_to_hex(self):
        # Test known float hex representation
        result = numbers.float_to_hex(3.14)
        self.assertIn("0x1.91eb851eb851fp+1", result)
    
    def test_float_to_dec(self):
        self.assertEqual(numbers.float_to_dec(3.14), "3.14")
        self.assertEqual(numbers.float_to_dec(0.0), "0.0")
    
    def test_hex_to_float(self):
        result = numbers.hex_to_float("0x1.91eb851eb851fp+1")
        self.assertAlmostEqual(result, 3.14, places=2)
    
    def test_float_to_ieee754_hex(self):
        # Test IEEE 754 representation
        result = numbers.float_to_ieee754_hex(1.0, 'double')
        self.assertEqual(result, "0x3ff0000000000000")
        
        result = numbers.float_to_ieee754_hex(1.0, 'single')
        self.assertEqual(result, "0x3f800000")
    
    def test_ieee754_hex_to_float(self):
        result = numbers.ieee754_hex_to_float("0x3ff0000000000000", 'double')
        self.assertEqual(result, 1.0)
        
        result = numbers.ieee754_hex_to_float("0x3f800000", 'single')
        self.assertEqual(result, 1.0)


class TestConvertNumber(unittest.TestCase):
    """Test main conversion function."""
    
    def test_decimal_to_hex(self):
        result = numbers.convert_number("255", "hex")
        self.assertEqual(result, "0xff")
    
    def test_decimal_to_bin(self):
        result = numbers.convert_number("10", "bin")
        self.assertEqual(result, "0b1010")
    
    def test_hex_to_decimal(self):
        result = numbers.convert_number("0xff", "dec")
        self.assertEqual(result, "255")
    
    def test_binary_to_decimal(self):
        result = numbers.convert_number("0b1010", "dec")
        self.assertEqual(result, "10")
    
    def test_float_to_float_hex(self):
        result = numbers.convert_number("3.14", "float-hex")
        self.assertIn("0x", result)
    
    def test_float_to_decimal(self):
        result = numbers.convert_number("3.14", "dec")
        self.assertEqual(result, "3.14")
    
    def test_integer_to_float(self):
        result = numbers.convert_number("42", "float")
        self.assertEqual(result, "42.0")
    
    def test_with_explicit_source_type(self):
        result = numbers.convert_number("ff", "dec", source_type='hex')
        self.assertEqual(result, "255")
    
    def test_invalid_conversion(self):
        with self.assertRaises(ValueError):
            numbers.convert_number("3.14", "bin")  # Float to binary not allowed


if __name__ == '__main__':
    unittest.main()