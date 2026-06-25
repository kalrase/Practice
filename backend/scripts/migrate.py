"""
Database migration script.

Creates all tables defined in the SQLAlchemy models.

Usage:
    python scripts/migrate.py
"""

import sys
import os

# Add parent directory to path so we can import src
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database import engine
from src.models.base import Base
from src.models.question import Question  # noqa: F401 -- ensure model is registered
from src.models.exam import Exam, ExamQuestion  # noqa: F401


def run_migration():
    print("Creating tables...")
    Base.metadata.create_all(bind=engine)
    print("Done. All tables created.")


if __name__ == "__main__":
    run_migration()
