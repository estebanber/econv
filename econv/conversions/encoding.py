"""
Encoding conversion functions for ASCII, Base64, and more.
"""

import base64
import re
from typing import Optional
import json


def is_base64(s: str) -> bool:
    """
    Check if a string looks like base64.
    
    Args:
        s: String to check
        
    Returns:
        True if string appears to be base64 encoded
    """
    # Base64 pattern: A-Z, a-z, 0-9, +, /, =
    # Must be valid length (multiple of 4)
    s = s.strip()
    
    # Remove whitespace
    s = re.sub(r'\s', '', s)
    
    # Check if it's empty
    if not s:
        return False
    
    # Check length (base64 strings are typically multiples of 4)
    if len(s) % 4 != 0:
        # Could still be base64 without padding
        # Add padding if needed
        padding_needed = (4 - len(s) % 4) % 4
        s += '=' * padding_needed
    
    # Check characters
    base64_pattern = re.compile(r'^[A-Za-z0-9+/]*={0,2}$')
    if not base64_pattern.match(s):
        return False
    
    # Try to decode to verify
    try:
        base64.b64decode(s, validate=True)
        return True
    except Exception:
        return False


def is_ascii(s: str) -> bool:
    """
    Check if a string is pure ASCII.
    
    Args:
        s: String to check
        
    Returns:
        True if string contains only ASCII characters
    """
    try:
        s.encode('ascii')
        return True
    except UnicodeEncodeError:
        return False


def ascii_to_base64(s: str) -> str:
    """
    Convert ASCII string to base64.
    
    Args:
        s: ASCII string
        
    Returns:
        Base64 encoded string
        
    Raises:
        UnicodeEncodeError: If string contains non-ASCII characters
    """
    # Ensure string is ASCII
    s.encode('ascii')
    
    # Encode to bytes, then base64
    bytes_data = s.encode('ascii')
    base64_bytes = base64.b64encode(bytes_data)
    return base64_bytes.decode('ascii')


def base64_to_ascii(s: str) -> str:
    """
    Convert base64 string to ASCII.
    
    Args:
        s: Base64 encoded string
        
    Returns:
        Decoded ASCII string
        
    Raises:
        ValueError: If string is not valid base64
    """
    # Remove whitespace
    s = re.sub(r'\s', '', s)
    
    # Add padding if needed
    padding_needed = (4 - len(s) % 4) % 4
    s += '=' * padding_needed
    
    try:
        # Decode base64 to bytes
        decoded_bytes = base64.b64decode(s, validate=True)
        
        # Convert to ASCII string
        return decoded_bytes.decode('ascii')
    except Exception as e:
        raise ValueError(f"Invalid base64 string: {e}")


def detect_encoding(s: str) -> str:
    """
    Detect the encoding of a string.
    
    Args:
        s: String to analyze
        
    Returns:
        'base64' or 'ascii'
    """
    s = s.strip()
    
    # Check if it's base64 first (more specific)
    if is_base64(s):
        return 'base64'
    
    # Check if it's ASCII
    if is_ascii(s):
        return 'ascii'
    
    # Default to ASCII if not base64
    return 'ascii'


def convert_encoding(
    value_str: str, 
    target_format: str,
    source_type: Optional[str] = None
) -> str:
    """
    Convert string from one encoding to another.
    
    Args:
        value_str: Input string
        target_format: Target encoding ('ascii' or 'base64')
        source_type: Source encoding ('ascii' or 'base64')
                    If None, will auto-detect
        
    Returns:
        Converted string
        
    Raises:
        ValueError: If conversion is not possible
    """
    # Auto-detect source type if not provided
    if source_type is None:
        source_type = detect_encoding(value_str)
    
    # Normalize formats
    target_format = target_format.lower()
    source_type = source_type.lower()
    
    if source_type == target_format:
        # No conversion needed
        return value_str
    
    if source_type == 'ascii' and target_format == 'base64':
        return ascii_to_base64(value_str)
    elif source_type == 'base64' and target_format == 'ascii':
        return base64_to_ascii(value_str)
    else:
        raise ValueError(f"Unsupported conversion: {source_type} -> {target_format}")


def format_encoding_output(
    original: str,
    converted: str,
    source_type: str,
    target_format: str,
    json_format: bool = False
) -> str:
    """
    Format encoding conversion output.
    
    Args:
        original: Original string
        converted: Converted string
        source_type: Source encoding type
        target_format: Target encoding format
        json_format: If True, return JSON format
        
    Returns:
        Formatted output string
    """
    if json_format:
        return json.dumps({
            "original": original,
            "converted": converted,
            "source_type": source_type,
            "target_format": target_format
        }, indent=2)
    else:
        return f"{original} ({source_type}) -> {converted} ({target_format})"


def encode_to_hex(s: str) -> str:
    """
    Encode ASCII string to hexadecimal.
    
    Args:
        s: ASCII string
        
    Returns:
        Hexadecimal string
    """
    bytes_data = s.encode('ascii')
    return bytes_data.hex()


def decode_from_hex(hex_str: str) -> str:
    """
    Decode hexadecimal to ASCII string.
    
    Args:
        hex_str: Hexadecimal string
        
    Returns:
        Decoded ASCII string
    """
    hex_str = hex_str.strip()
    if hex_str.lower().startswith('0x'):
        hex_str = hex_str[2:]
    
    bytes_data = bytes.fromhex(hex_str)
    return bytes_data.decode('ascii')