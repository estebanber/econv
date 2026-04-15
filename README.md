# econv - Unit Conversion CLI

A command-line tool for unit conversions including numbers, timestamps, and encodings.

## Features

### Number Conversions
- Decimal to/from Hexadecimal, Binary
- Float to IEEE 754 hex representation (64-bit and 32-bit)
- Auto-detection of number type (decimal, hex, binary, float)
- Show all conversions by default (omit target format)

### Timestamp Conversions
- Auto-detect seconds vs milliseconds (or use `--ms` flag)
- Convert to UTC or local time
- Calculate difference from now or between timestamps
- Human-readable duration formatting

### Encoding Conversions
- ASCII to/from Base64
- ASCII to Hexadecimal
- Auto-detection of encoding type

## Installation

### From source
```bash
cd convert
pip install .
```

### Development installation
```bash
cd convert
pip install -e .
```

## Usage

### Number Conversions
```bash
# Show all conversions (integer)
econv num 255               # Output: dec, hex, bin conversions

# Show all conversions (float)
econv num 3.14              # Output: dec, float-hex (64-bit), float-hex32 (32-bit) conversions

# Specific conversions (when target format specified)
econv num 255 hex           # Output: 255 (int) -> 0xff (hex)
econv num 0xff dec          # Output: 0xff (hex) -> 255 (dec)
econv num 3.14 float-hex    # Output: 3.14 (float) -> 0x40091eb851eb851f (64-bit float-hex)
econv num 3.14 float-hex32  # Output: 3.14 (float) -> 0x4048f5c3 (32-bit float-hex)
econv num 0b1010 dec        # Output: 0b1010 (bin) -> 10 (dec)
```

### Timestamp Conversions
```bash
# Convert timestamp to all formats (auto-detect seconds/milliseconds)
econv time 1616161616       # Shows UTC, local, and diff from now
econv time 1616161616000    # Milliseconds auto-detected

# Convert timestamp to UTC only
econv time 1616161616 utc

# Convert timestamp to local time only
econv time 1616161616 local

# Difference from now
econv time 1616161616 diff

# Difference between two timestamps (auto-detect)
econv time diff 1616161616 1616248016

# Difference between two timestamps (force milliseconds)
econv time diffms 1616161616000 1616248016000

# Use 'now' or 'today'
econv time now
econv time today

# Force milliseconds for single timestamp (overrides auto-detection)
econv time --ms 1616161616000
```

### Encoding Conversions
```bash
# ASCII to Base64
econv encode "hello" base64  # Output: hello (ascii) -> aGVsbG8= (base64)

# Base64 to ASCII
econv encode "aGVsbG8=" ascii  # Output: aGVsbG8= (base64) -> hello (ascii)

# ASCII to Hex
econv encode "hello" hex     # Output: hello (ascii) -> 68656c6c6f (hex)
```

### JSON Output
Add `--json` flag for machine-readable output:
```bash
econv num 255 hex --json
# Output:
# {
#   "original": "255",
#   "converted": "0xff",
#   "source_type": "int",
#   "target_format": "hex"
# }
```

### Help and Version
```bash
econv --version    # Show version
econv --help       # Show general help
econv num --help   # Show help for number conversion
```

## Planned Features

- TUI mode with interactive input boxes
- Additional unit conversions (temperature, length, etc.)
- Batch processing
- History and favorites

## Development

### Running tests
```bash
cd convert
python -m pytest tests/
```

### Code style
This project uses type hints and follows Python best practices.

## License

MIT License - see LICENSE file for details.