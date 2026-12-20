import sqlite3
from pathlib import Path
import pandas as pd

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "feedback.db"
COLUMNS = ["id", "customer", "source", "feedback", "feedback_date", "sentiment", "topic", "urgency", "summary", "created_at"]

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)

def init_db():
    with connect() as con:
        con.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id TEXT PRIMARY KEY, customer TEXT, source TEXT, feedback TEXT NOT NULL,
            feedback_date TEXT, sentiment TEXT, topic TEXT, urgency TEXT, summary TEXT, created_at TEXT
        )
        """)

def add_feedback(item):
    with connect() as con:
        con.execute(
            "INSERT OR REPLACE INTO feedback VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            tuple(item.get(col, "") for col in COLUMNS)
        )

def load_feedback():
    init_db()
    with connect() as con:
        return pd.read_sql_query("SELECT * FROM feedback", con)

def update_feedback_analysis(feedback_id, analysis):
    """Update model-derived fields for an existing feedback record."""
    with connect() as con:
        con.execute(
            "UPDATE feedback SET sentiment=?, topic=?, urgency=?, summary=? WHERE id=?",
            (
                analysis.get("sentiment", "Unknown"),
                analysis.get("topic", "Other"),
                analysis.get("urgency", "Medium"),
                analysis.get("summary", ""),
                feedback_id,
            ),
        )


def delete_all_feedback():
    with connect() as con:
        con.execute("DELETE FROM feedback")
