"""
Allow econv to be run as a module with: python -m econv
"""

import sys
from .cli import main

if __name__ == '__main__':
    sys.exit(main())