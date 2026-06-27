"""
app package initialization.

Re‑exports core sub‑modules for convenient imports.
"""

from . import models, schemas, crud, router, database  # noqa: F401

__all__ = [
    "models",
    "schemas",
    "crud",
    "router",
    "database",
]

__version__ = "0.1.0"