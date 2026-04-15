"""
econv - A CLI tool for unit conversions.
"""

__version__ = "0.1.0"
__author__ = "eberna"

from . import cli
from .conversions import numbers, time, encoding

__all__ = ["cli", "numbers", "time", "encoding", "__version__"]