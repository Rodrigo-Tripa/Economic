"""Data acquisition, processing, and management components."""
from .eurostat_client import EurostatClient
from .storage import Storage

__all__ = [
    "EurostatClient",
    "Storage",
]