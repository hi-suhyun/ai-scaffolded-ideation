"""Vercel serverless entrypoint for the FastAPI backend.

Vercel's Python runtime serves the module-level ASGI ``app`` object directly.
"""

import sys
from pathlib import Path

# Ensure the backend root (which contains the ``app`` package) is importable
# regardless of Vercel's working directory.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.main import app  # noqa: E402

__all__ = ["app"]
