"""
One-time migration script: adds new columns and tables to the existing database.
Run this from the backend/ directory: python migrate_db.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from app import app
from models import db

with app.app_context():
    # db.create_all() handles new tables; existing tables keep their data.
    db.create_all()

    # Add columns to existing tables using raw SQL (SQLite doesn't support ALTER TABLE ADD COLUMN IF NOT EXISTS)
    with db.engine.connect() as conn:
        # Doctor table - add status columns if missing
        existing_cols = [row[1] for row in conn.execute(db.text("PRAGMA table_info(doctors)")).fetchall()]
        if 'status' not in existing_cols:
            conn.execute(db.text("ALTER TABLE doctors ADD COLUMN status VARCHAR(20) DEFAULT 'available'"))
            print("  Added: doctors.status")
        if 'status_note' not in existing_cols:
            conn.execute(db.text("ALTER TABLE doctors ADD COLUMN status_note TEXT"))
            print("  Added: doctors.status_note")
        conn.commit()

    print("\n✅ Migration complete! New tables and columns added successfully.")
    print("   New tables: doctor_leaves, payments")
    print("   New columns: doctors.status, doctors.status_note")
