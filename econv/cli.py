"""
Command-line interface for econv.
"""

import argparse
import sys
from typing import List, Optional

from . import __version__
from .conversions import numbers, time, encoding
from .tui import run_tui


class EconvCLI:
    """Main CLI class for econv."""
    
    def __init__(self, args: Optional[List[str]] = None):
        """
        Initialize the CLI.
        
        Args:
            args: Command line arguments (defaults to sys.argv[1:])
        """
        self.args = args
        self.parser = self._create_parser()
    
    def _create_parser(self) -> argparse.ArgumentParser:
        """Create the main argument parser."""
        parser = argparse.ArgumentParser(
            prog='econv',
            description='A CLI tool for unit conversions (numbers, timestamps, encodings)',
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  econv num 255            Show all conversions (dec, hex, bin)
  econv num 255 hex        Convert decimal 255 to hex (0xff)
  econv num 0xff dec       Convert hex to decimal
  econv num 3.14           Show float conversions (dec, 64-bit hex, 32-bit hex)
  econv num 3.14 float-hex   Convert float to 64-bit IEEE 754 hex
  econv num 3.14 float-hex32 Convert float to 32-bit IEEE 754 hex
  econv time 1616161616      Show timestamp in UTC, local, and diff
  econv time 1616161616 utc  Show timestamp in UTC only
  econv time diff 1616161616 1616248016  Difference between timestamps (auto-detect)
  econv time diffms 1616161616000 1616248016000  Difference (treat as milliseconds)
  econv time --ms 1616161616000      Force milliseconds for single timestamp
  econv encode "hello" base64 Encode ASCII to base64
  econv encode "aGVsbG8=" ascii  Decode base64 to ASCII
            """
        )
        
        parser.add_argument(
            '--version', 
            action='version', 
            version=f'econv {__version__}'
        )
        
        parser.add_argument(
            '--json', 
            action='store_true', 
            help='Output in JSON format'
        )
        
        # Create subparsers
        subparsers = parser.add_subparsers(
            dest='command', 
            help='Conversion category',
            required=True
        )
        
        # Number conversion subparser
        num_parser = subparsers.add_parser(
            'num', 
            help='Number conversions (decimal, hex, binary, float)'
        )
        num_parser.add_argument(
            'value', 
            help='Number value to convert'
        )
        num_parser.add_argument(
            'target_format', 
            nargs='?',
            default=None,
            choices=['hex', 'bin', 'dec', 'float', 'float-hex', 'float-hex32', 'ieee754', 'ieee754-32'],
            help='Target format (default: show all conversions)'
        )
        num_parser.add_argument(
            '--from',
            dest='source_type',
            choices=['int', 'float', 'hex', 'bin'],
            help='Source number type (auto-detect if not specified)'
        )
        
        # Time conversion subparser
        time_parser = subparsers.add_parser(
            'time', 
            help='Timestamp conversions'
        )
        time_subparsers = time_parser.add_subparsers(
            dest='time_command', 
            help='Time operation',
            required=False  # Allow default command
        )
        
        # Default time command (single timestamp)
        time_default = time_subparsers.add_parser(
            'default', 
            help='Convert timestamp to UTC, local, and diff',
            aliases=['to']
        )
        time_default.add_argument(
            '--ms',
            action='store_true',
            help='Treat timestamp as milliseconds (default: auto-detect)'
        )
        time_default.add_argument(
            'timestamp', 
            help='Timestamp value (seconds or milliseconds), "now", or "today"'
        )
        time_default.add_argument(
            'format', 
            nargs='?',
            default='all',
            choices=['utc', 'local', 'diff', 'all'],
            help='Output format (default: all)'
        )
        
        # Time diff command (seconds, auto-detect)
        time_diff = time_subparsers.add_parser(
            'diff', 
            help='Calculate difference between two timestamps (auto-detect seconds/milliseconds)'
        )
        time_diff.add_argument(
            'timestamp1', 
            help='First timestamp'
        )
        time_diff.add_argument(
            'timestamp2', 
            help='Second timestamp'
        )
        
        # Time diffms command (force milliseconds)
        time_diffms = time_subparsers.add_parser(
            'diffms', 
            help='Calculate difference between two timestamps (treat as milliseconds)'
        )
        time_diffms.add_argument(
            'timestamp1', 
            help='First timestamp'
        )
        time_diffms.add_argument(
            'timestamp2', 
            help='Second timestamp'
        )
        
        # Hidden default subparser to allow `econv time <timestamp>` directly
        time_default_hidden = time_subparsers.add_parser(
            '',  # Empty string as subcommand
            help=argparse.SUPPRESS
        )
        time_default_hidden.add_argument(
            '--ms',
            action='store_true',
            help=argparse.SUPPRESS
        )
        time_default_hidden.add_argument(
            'timestamp', 
            help='Timestamp value (seconds or milliseconds), "now", or "today"'
        )
        time_default_hidden.add_argument(
            'format', 
            nargs='?',
            default='all',
            choices=['utc', 'local', 'diff', 'all'],
            help=argparse.SUPPRESS
        )
        
        # Encoding subparser
        encode_parser = subparsers.add_parser(
            'encode', 
            help='Encoding conversions (ASCII, Base64)'
        )
        encode_parser.add_argument(
            'value', 
            help='String value to convert'
        )
        encode_parser.add_argument(
            'target_encoding', 
            nargs='?',
            default='base64',
            choices=['ascii', 'base64', 'hex'],
            help='Target encoding (default: base64)'
        )
        encode_parser.add_argument(
            '--from',
            dest='source_encoding',
            choices=['ascii', 'base64'],
            help='Source encoding (auto-detect if not specified)'
        )
        
        # TUI subparser (future)
        tui_parser = subparsers.add_parser(
            'tui', 
            help='Interactive TUI mode (coming soon)'
        )
        
        return parser
    
    def run(self) -> int:
        """
        Run the CLI with parsed arguments.
        
        Returns:
            Exit code (0 for success, non-zero for error)
        """
        # Ensure we have a list of arguments
        args_list = self.args if self.args is not None else sys.argv[1:]
        
        # Preprocess arguments: if 'time' subcommand is given without a known subcommand,
        # insert 'default' automatically.
        known_time_subcommands = {'default', 'to', 'diff', 'diffms'}
        time_idx = None
        for i, arg in enumerate(args_list):
            if arg == 'time':
                time_idx = i
                break
        if time_idx is not None and time_idx + 1 < len(args_list):
            next_arg = args_list[time_idx + 1]
            if next_arg not in known_time_subcommands:
                args_list.insert(time_idx + 1, 'default')
        
        try:
            args = self.parser.parse_args(args_list)
            
            if args.command == 'num':
                return self._handle_num(args)
            elif args.command == 'time':
                return self._handle_time(args)
            elif args.command == 'encode':
                return self._handle_encode(args)
            elif args.command == 'tui':
                run_tui()
                return 0
            else:
                self.parser.print_help()
                return 1
                
        except KeyboardInterrupt:
            print("\nInterrupted by user", file=sys.stderr)
            return 130
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
    
    def _handle_num(self, args: argparse.Namespace) -> int:
        """
        Handle number conversion command.
        
        Args:
            args: Parsed arguments
            
        Returns:
            Exit code
        """
        try:
            # Get source type for display
            if args.source_type:
                source_type = args.source_type
                # Parse value based on source_type
                if source_type == 'int':
                    value = int(args.value)
                elif source_type == 'float':
                    value = float(args.value)
                elif source_type == 'hex':
                    value = numbers.hex_to_int(args.value)
                elif source_type == 'bin':
                    value = numbers.bin_to_int(args.value)
                else:
                    raise ValueError(f"Unknown source type: {source_type}")
            else:
                value, source_type = numbers.detect_number_type(args.value)
            
            if args.target_format is not None:
                # Single conversion
                result = numbers.convert_number(
                    args.value,
                    args.target_format,
                    args.source_type
                )
                output = numbers.format_number_output(
                    args.value,
                    result,
                    source_type,
                    args.target_format,
                    json_format=args.json
                )
                print(output)
            else:
                # Show multiple conversions
                if source_type in ('int', 'hex', 'bin'):
                    # Integer conversions: dec, hex, bin
                    target_formats = ['dec', 'hex', 'bin']
                elif source_type == 'float':
                    # Float conversions: dec, 64-bit float-hex, 32-bit float-hex32
                    target_formats = ['dec', 'float-hex', 'float-hex32']
                else:
                    target_formats = ['dec', 'hex', 'bin']  # fallback
                
                if args.json:
                    import json
                    conversions = {}
                    for fmt in target_formats:
                        try:
                            result = numbers.convert_number(
                                args.value,
                                fmt,
                                args.source_type
                            )
                            conversions[fmt] = result
                        except ValueError:
                            pass  # skip unsupported conversions
                    output = json.dumps({
                        "original": args.value,
                        "source_type": source_type,
                        "conversions": conversions
                    }, indent=2)
                    print(output)
                else:
                    lines = []
                    for fmt in target_formats:
                        try:
                            result = numbers.convert_number(
                                args.value,
                                fmt,
                                args.source_type
                            )
                            lines.append(numbers.format_number_output(
                                args.value,
                                result,
                                source_type,
                                fmt,
                                json_format=False
                            ))
                        except ValueError:
                            pass  # skip unsupported conversions
                    print('\n'.join(lines))
            return 0
            
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
    
    def _handle_time(self, args: argparse.Namespace) -> int:
        """
        Handle time conversion command.
        
        Args:
            args: Parsed arguments
            
        Returns:
            Exit code
        """
        def adjust_timestamp(ts_val, original_str, force_ms=False):
            """Convert milliseconds to seconds if needed and not special keyword."""
            if original_str.lower() in ('now', 'today'):
                return ts_val
            if force_ms:
                return ts_val / 1000
            # Auto-detect: if timestamp >= 1e12, treat as milliseconds
            if ts_val >= 1e12:
                return ts_val / 1000
            return ts_val
        
        try:
            # Determine which subcommand we're using
            time_cmd = args.time_command
            
            # Handle diff subcommands
            if time_cmd == 'diff':
                # Auto-detect seconds/milliseconds for each timestamp
                ts1_str, ts2_str = args.timestamp1, args.timestamp2
                ts1 = time.parse_timestamp_input(ts1_str)
                ts2 = time.parse_timestamp_input(ts2_str)
                ts1 = adjust_timestamp(ts1, ts1_str, force_ms=False)
                ts2 = adjust_timestamp(ts2, ts2_str, force_ms=False)
                
                diff_seconds, diff_readable = time.diff_between(ts1, ts2)
                
                output = time.format_diff_output(
                    ts1_str,
                    ts2_str,
                    diff_seconds,
                    diff_readable,
                    json_format=args.json
                )
                print(output)
                return 0
                
            elif time_cmd == 'diffms':
                # Force milliseconds for both timestamps
                ts1_str, ts2_str = args.timestamp1, args.timestamp2
                ts1 = time.parse_timestamp_input(ts1_str)
                ts2 = time.parse_timestamp_input(ts2_str)
                ts1 = adjust_timestamp(ts1, ts1_str, force_ms=True)
                ts2 = adjust_timestamp(ts2, ts2_str, force_ms=True)
                
                diff_seconds, diff_readable = time.diff_between(ts1, ts2)
                
                output = time.format_diff_output(
                    ts1_str,
                    ts2_str,
                    diff_seconds,
                    diff_readable,
                    json_format=args.json
                )
                print(output)
                return 0
                
            else:
                # Default mode (single timestamp)
                # time_cmd may be None, 'default', 'to', or empty string
                ts = time.parse_timestamp_input(args.timestamp)
                force_ms = args.ms if hasattr(args, 'ms') else False
                ts = adjust_timestamp(ts, args.timestamp, force_ms=force_ms)
                
                if args.format == 'utc':
                    utc_str = time.timestamp_to_utc(ts, iso_format=False)
                    if args.json:
                        import json
                        print(json.dumps({"utc": utc_str}, indent=2))
                    else:
                        print(f"UTC: {utc_str}")
                    return 0
                    
                elif args.format == 'local':
                    local_str = time.timestamp_to_local(ts, iso_format=False)
                    if args.json:
                        import json
                        print(json.dumps({"local": local_str}, indent=2))
                    else:
                        print(f"Local: {local_str}")
                    return 0
                    
                elif args.format == 'diff':
                    diff_seconds, diff_readable = time.diff_from_now(ts)
                    if args.json:
                        import json
                        print(json.dumps({
                            "diff_seconds": diff_seconds,
                            "diff_readable": diff_readable
                        }, indent=2))
                    else:
                        print(f"Diff: {diff_readable} ({diff_seconds} seconds)")
                    return 0
                    
                else:  # 'all' or default
                    utc_str = time.timestamp_to_utc(ts, iso_format=False)
                    local_str = time.timestamp_to_local(ts, iso_format=False)
                    diff_seconds, diff_readable = time.diff_from_now(ts)
                    
                    output = time.format_time_output(
                        args.timestamp,
                        utc_str,
                        local_str,
                        diff_seconds,
                        diff_readable,
                        json_format=args.json
                    )
                    print(output)
                    return 0
                    
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
    
    def _handle_encode(self, args: argparse.Namespace) -> int:
        """
        Handle encoding conversion command.
        
        Args:
            args: Parsed arguments
            
        Returns:
            Exit code
        """
        try:
            # Handle hex encoding specially
            if args.target_encoding == 'hex':
                if args.source_encoding and args.source_encoding != 'ascii':
                    raise ValueError("Hex encoding only supports ASCII source")
                
                result = encoding.encode_to_hex(args.value)
                source_type = args.source_encoding or 'ascii'
                
            else:
                result = encoding.convert_encoding(
                    args.value,
                    args.target_encoding,
                    args.source_encoding
                )
                
                # Get source type for display
                if args.source_encoding:
                    source_type = args.source_encoding
                else:
                    source_type = encoding.detect_encoding(args.value)
            
            output = encoding.format_encoding_output(
                args.value,
                result,
                source_type,
                args.target_encoding,
                json_format=args.json
            )
            print(output)
            return 0
            
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1


def main(args: Optional[List[str]] = None) -> int:
    """
    Main entry point for econv CLI.
    
    Args:
        args: Command line arguments (defaults to sys.argv[1:])
        
    Returns:
        Exit code
    """
    cli = EconvCLI(args)
    return cli.run()


if __name__ == '__main__':
    sys.exit(main())