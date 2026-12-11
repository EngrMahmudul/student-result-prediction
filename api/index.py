"""Vercel serverless entrypoint for the Flask app.

Vercel calls this file; it imports the Flask app from app.py
in the project root. No code runs here on import beyond that.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app  # noqa: E402
