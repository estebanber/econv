"""
Number conversion functions for decimal, hexadecimal, binary, and float.
"""

import re
from typing import Tuple, Union, Optional
import struct


def detect_number_type(s: str) -> Tuple[Union[int, float], str]:
    """
    Detect the type of number from its string representation.
    
    Args:
        s: String representation of a number
        
    Returns:
        Tuple of (parsed_value, type_name)
        type_name can be: 'int', 'float', 'hex', 'bin'
    
    Raises:
        ValueError: If the string cannot be parsed as a number
    """
    s = s.strip()
    
    # Check for binary (0b...)
    if s.lower().startswith('0b'):
        try:
            value = int(s, 2)
            return value, 'bin'
        except ValueError:
            pass
    
    # Check for hex (0x...)
    if s.lower().startswith('0x'):
        try:
            value = int(s, 16)
            return value, 'hex'
        except ValueError:
            pass
    
    # Check for float (contains decimal point or exponent)
    if re.match(r'^[-+]?\d*\.\d+([eE][-+]?\d+)?$', s):
        try:
            value = float(s)
            return value, 'float'
        except ValueError:
            pass
    
    # Check for integer
    if re.match(r'^[-+]?\d+$', s):
        try:
            value = int(s)
            return value, 'int'
        except ValueError:
            pass
    
    raise ValueError(f"Cannot parse '{s}' as a number")


def int_to_hex(value: int) -> str:
    """Convert integer to hexadecimal string (with 0x prefix)."""
    if value < 0:
        return f"-0x{abs(value):x}"
    return f"0x{value:x}"


def int_to_bin(value: int) -> str:
    """Convert integer to binary string (with 0b prefix)."""
    if value < 0:
        return f"-0b{abs(value):b}"
    return f"0b{value:b}"


def int_to_dec(value: int) -> str:
    """Convert integer to decimal string."""
    return str(value)


def hex_to_int(hex_str: str) -> int:
    """Convert hexadecimal string to integer."""
    hex_str = hex_str.strip()
    if hex_str.lower().startswith('0x'):
        hex_str = hex_str[2:]
    return int(hex_str, 16)


def bin_to_int(bin_str: str) -> int:
    """Convert binary string to integer."""
    bin_str = bin_str.strip()
    if bin_str.lower().startswith('0b'):
        bin_str = bin_str[2:]
    return int(bin_str, 2)


def float_to_hex(value: float) -> str:
    """Convert float to its hexadecimal representation (Python's float.hex())."""
    return value.hex()


def float_to_dec(value: float) -> str:
    """Convert float to decimal string."""
    return str(value)


def hex_to_float(hex_str: str) -> float:
    """Convert hexadecimal representation to float."""
    hex_str = hex_str.strip()
    return float.fromhex(hex_str)


def float_to_ieee754_hex(value: float, precision: str = 'double') -> str:
    """
    Convert float to IEEE 754 hex representation.
    
    Args:
        value: Float value
        precision: 'single' for 32-bit, 'double' for 64-bit
        
    Returns:
        Hex string representing the IEEE 754 representation
    """
    if precision == 'single':
        # 32-bit float
        packed = struct.pack('!f', value)
        hex_val = packed.hex()
        return f"0x{hex_val}"
    else:
        # 64-bit double (default)
        packed = struct.pack('!d', value)
        hex_val = packed.hex()
        return f"0x{hex_val}"


def ieee754_hex_to_float(hex_str: str, precision: str = 'double') -> float:
    """
    Convert IEEE 754 hex representation to float.
    
    Args:
        hex_str: Hex string representing IEEE 754 value
        precision: 'single' for 32-bit, 'double' for 64-bit
        
    Returns:
        Float value
    """
    hex_str = hex_str.strip()
    if hex_str.lower().startswith('0x'):
        hex_str = hex_str[2:]
    
    # Convert hex string to bytes
    bytes_data = bytes.fromhex(hex_str)
    
    if precision == 'single':
        # 32-bit float
        return struct.unpack('!f', bytes_data)[0]
    else:
        # 64-bit double
        return struct.unpack('!d', bytes_data)[0]


def convert_number(
    value_str: str, 
    target_format: str,
    source_type: Optional[str] = None
) -> str:
    """
    Convert a number from one format to another.
    
    Args:
        value_str: String representation of the number
        target_format: Target format ('hex', 'bin', 'dec', 'float', 'float-hex', 'float-hex32', 'ieee754', 'ieee754-32')
        source_type: Optional source type ('int', 'float', 'hex', 'bin')
                    If None, will auto-detect
        
    Returns:
        String representation of the converted number
        
    Raises:
        ValueError: If conversion is not possible
    """
    # Auto-detect source type if not provided
    if source_type is None:
        value, detected_type = detect_number_type(value_str)
    else:
        # Parse based on provided source type
        if source_type == 'int':
            value = int(value_str)
        elif source_type == 'float':
            value = float(value_str)
        elif source_type == 'hex':
            value = hex_to_int(value_str)
        elif source_type == 'bin':
            value = bin_to_int(value_str)
        else:
            raise ValueError(f"Unknown source type: {source_type}")
        detected_type = source_type
    
    # Perform conversion based on target format
    target_format = target_format.lower()
    
    if target_format == 'hex':
        if isinstance(value, float):
            # Convert float to its hex representation
            return float_to_hex(value)
        else:
            return int_to_hex(value)
    
    elif target_format == 'bin':
        if isinstance(value, float):
            raise ValueError("Cannot convert float to binary")
        return int_to_bin(value)
    
    elif target_format == 'dec':
        if isinstance(value, float):
            return float_to_dec(value)
        else:
            return str(value)
    
    elif target_format == 'float':
        if isinstance(value, float):
            return str(value)
        else:
            # Convert integer to float string
            return str(float(value))
    
    elif target_format == 'float-hex':
        if isinstance(value, float):
            return float_to_ieee754_hex(value, 'double')
        else:
            # Convert integer to float then to hex
            return float_to_ieee754_hex(float(value), 'double')
    
    elif target_format == 'ieee754':
        if isinstance(value, float):
            return float_to_ieee754_hex(value, 'double')
        else:
            return float_to_ieee754_hex(float(value), 'double')
    
    elif target_format == 'float-hex32':
        if isinstance(value, float):
            return float_to_ieee754_hex(value, 'single')
        else:
            # Convert integer to float then to 32-bit hex
            return float_to_ieee754_hex(float(value), 'single')
    
    elif target_format == 'ieee754-32':
        if isinstance(value, float):
            return float_to_ieee754_hex(value, 'single')
        else:
            return float_to_ieee754_hex(float(value), 'single')
    
    else:
        raise ValueError(f"Unknown target format: {target_format}")


def format_number_output(
    original: str, 
    converted: str, 
    source_type: str, 
    target_format: str,
    json_format: bool = False
) -> str:
    """
    Format the conversion output.
    
    Args:
        original: Original string value
        converted: Converted value string
        source_type: Source number type
        target_format: Target format
        json_format: If True, return JSON format
        
    Returns:
        Formatted output string
    """
    if json_format:
        import json
        return json.dumps({
            "original": original,
            "converted": converted,
            "source_type": source_type,
            "target_format": target_format
        }, indent=2)
    else:
        return f"{original} ({source_type}) -> {converted} ({target_format})"