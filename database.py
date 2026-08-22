import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Any, Optional

def init_db(db_path: str = "data/candidates.db") -> None:
    """Initializes the SQLite database and creates the candidates table if it doesn't exist."""
    # Ensure parent directory exists (using project structure)
    import os
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            filename TEXT,
            file_hash TEXT,
            skills TEXT,
            education TEXT,
            experience TEXT,
            years_experience REAL,
            matched_skills TEXT,
            missing_skills TEXT,
            match_score REAL,
            extracted_text TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()

def insert_candidate(candidate_data: Dict[str, Any], db_path: str = "data/candidates.db") -> int:
    """Inserts a new candidate profile into the database."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Convert lists/dicts to JSON strings
    skills = json.dumps(candidate_data.get("skills", []))
    education = json.dumps(candidate_data.get("education", []))
    experience = json.dumps(candidate_data.get("experience", []))
    matched_skills = json.dumps(candidate_data.get("matched_skills", []))
    missing_skills = json.dumps(candidate_data.get("missing_skills", []))
    
    created_at = candidate_data.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    
    cursor.execute("""
        INSERT INTO candidates (
            name, email, phone, filename, file_hash, skills, education, experience,
            years_experience, matched_skills, missing_skills, match_score, extracted_text, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        candidate_data.get("name", "Unknown"),
        candidate_data.get("email", ""),
        candidate_data.get("phone", ""),
        candidate_data.get("filename", ""),
        candidate_data.get("file_hash", ""),
        skills,
        education,
        experience,
        candidate_data.get("years_experience", 0.0),
        matched_skills,
        missing_skills,
        candidate_data.get("match_score", 0.0),
        candidate_data.get("extracted_text", ""),
        created_at
    ))
    
    candidate_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return candidate_id

def get_candidate_by_hash(file_hash: str, db_path: str = "data/candidates.db") -> Optional[Dict[str, Any]]:
    """Checks if a file with the same hash exists and returns it."""
    if not file_hash:
        return None
    conn = sqlite3.connect(db_path)
    # Return as dictionary
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM candidates WHERE file_hash = ?", (file_hash,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return dict_from_row(row)
    return None

def get_candidate_by_filename(filename: str, db_path: str = "data/candidates.db") -> Optional[Dict[str, Any]]:
    """Checks if a file with the same filename exists and returns it."""
    if not filename:
        return None
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM candidates WHERE filename = ?", (filename,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return dict_from_row(row)
    return None

def get_all_candidates(db_path: str = "data/candidates.db") -> List[Dict[str, Any]]:
    """Retrieves all candidates from the database, sorted by match score descending."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM candidates ORDER BY match_score DESC, years_experience DESC")
    rows = cursor.fetchall()
    conn.close()
    
    return [dict_from_row(row) for row in rows]

def get_candidate_by_id(candidate_id: int, db_path: str = "data/candidates.db") -> Optional[Dict[str, Any]]:
    """Retrieves a candidate by their database ID."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM candidates WHERE id = ?", (candidate_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return dict_from_row(row)
    return None

def update_candidate(candidate_id: int, candidate_data: Dict[str, Any], db_path: str = "data/candidates.db") -> None:
    """Updates an existing candidate profile."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    skills = json.dumps(candidate_data.get("skills", []))
    education = json.dumps(candidate_data.get("education", []))
    experience = json.dumps(candidate_data.get("experience", []))
    matched_skills = json.dumps(candidate_data.get("matched_skills", []))
    missing_skills = json.dumps(candidate_data.get("missing_skills", []))
    
    cursor.execute("""
        UPDATE candidates SET
            name = ?, email = ?, phone = ?, filename = ?, file_hash = ?, skills = ?,
            education = ?, experience = ?, years_experience = ?, matched_skills = ?,
            missing_skills = ?, match_score = ?, extracted_text = ?
        WHERE id = ?
    """, (
        candidate_data.get("name", "Unknown"),
        candidate_data.get("email", ""),
        candidate_data.get("phone", ""),
        candidate_data.get("filename", ""),
        candidate_data.get("file_hash", ""),
        skills,
        education,
        experience,
        candidate_data.get("years_experience", 0.0),
        matched_skills,
        missing_skills,
        candidate_data.get("match_score", 0.0),
        candidate_data.get("extracted_text", ""),
        candidate_id
    ))
    conn.commit()
    conn.close()

def delete_candidate(candidate_id: int, db_path: str = "data/candidates.db") -> None:
    """Deletes a candidate by their database ID."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM candidates WHERE id = ?", (candidate_id,))
    conn.commit()
    conn.close()

def clear_all_candidates(db_path: str = "data/candidates.db") -> None:
    """Clears all candidates from the table."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM candidates")
    conn.commit()
    conn.close()

def dict_from_row(row: sqlite3.Row) -> Dict[str, Any]:
    """Helper to convert a sqlite3 Row to a dictionary and parse JSON fields."""
    d = dict(row)
    # Parse JSON strings back to lists/dicts
    for field in ["skills", "education", "experience", "matched_skills", "missing_skills"]:
        if d.get(field):
            try:
                d[field] = json.loads(d[field])
            except Exception:
                d[field] = []
        else:
            d[field] = []
    return d
