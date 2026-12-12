"""Static dead-code finder for Python projects."""

from .core import DeadCodeReport, Finding, scan_project, unused_imports

__version__ = "0.1.0"
__all__ = ["DeadCodeReport", "Finding", "scan_project", "unused_imports"]
