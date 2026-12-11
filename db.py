import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "surya_saathi.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS dpr_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                applicant_name TEXT NOT NULL,
                village TEXT,
                district TEXT,
                project_type TEXT,
                capacity_kw REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS enquiries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                applicant_name TEXT NOT NULL,
                category TEXT NOT NULL,
                village TEXT NOT NULL,
                district TEXT,
                phone TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

def save_dpr_request(applicant_name, village, district, project_type, capacity):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO dpr_requests
            (applicant_name, village, district, project_type, capacity_kw)
            VALUES (?, ?, ?, ?, ?)
        """, (applicant_name, village, district, project_type, capacity))

def get_dpr_requests():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT id, applicant_name, village, district, project_type,
                   capacity_kw, created_at
            FROM dpr_requests ORDER BY id DESC
        """).fetchall()
        return [dict(row) for row in rows]

def save_enquiry(applicant_name, category, village, district, phone):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO enquiries
            (applicant_name, category, village, district, phone)
            VALUES (?, ?, ?, ?, ?)
        """, (applicant_name, category, village, district, phone))

def get_enquiries():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT id, applicant_name, category, village, district,
                   phone, status, created_at
            FROM enquiries ORDER BY id DESC
        """).fetchall()
        return [dict(row) for row in rows]

def update_enquiry_status(enquiry_id, status):
    if status not in {"Pending", "Approved", "Rejected"}:
        raise ValueError("Invalid enquiry status.")
    with get_connection() as conn:
        conn.execute(
            "UPDATE enquiries SET status = ? WHERE id = ?",
            (status, enquiry_id),
        )
