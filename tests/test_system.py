import pytest
import os
import json
import sqlite3
from datetime import datetime

# Import components
import extractor
import matcher
import database
import exporter
import utils

# 1. Test Match Score Calculation & Core Matching Formula
def test_matching_formula():
    required_skills = ["Python", "SQL", "Git", "Django"]
    candidate_skills = ["Python", "SQL", "Git", "React"]
    
    result = matcher.calculate_match(candidate_skills, required_skills)
    
    # 3 out of 4 skills found: (3/4)*100 = 75%
    assert result["match_score"] == 75.0
    assert "Python" in result["matched_skills"]
    assert "SQL" in result["matched_skills"]
    assert "Git" in result["matched_skills"]
    assert "Django" in result["missing_skills"]
    assert "React" not in result["matched_skills"]

def test_matching_empty_requirements():
    result = matcher.calculate_match(["Python"], [])
    assert result["match_score"] == 0.0
    assert "warning" in result

# 2. Test Email Extraction
def test_extract_email():
    text_with_email = "John Doe\nEmail: john.doe@example.com\nPhone: 12345"
    email = extractor.extract_email(text_with_email)
    assert email == "john.doe@example.com"
    
    text_no_email = "No email here."
    assert extractor.extract_email(text_no_email) == ""

# 3. Test Phone Extraction
def test_extract_phone_pakistani_formats():
    test_cases = [
        ("My phone is +92 300 1234567.", "+92 300 1234567"),
        ("Call 0300-1234567 today.", "0300-1234567"),
        ("Phone: 03001234567", "03001234567"),
        ("Contact at +92-321-7654321.", "+92-321-7654321")
    ]
    for text, expected in test_cases:
        phone = extractor.extract_phone(text)
        assert phone == expected

# 4. Test Skill Extraction
def test_extract_skills():
    text = "Experienced software engineer with expertise in Python, django, and PostgresQL, also knows c++."
    extracted = extractor.extract_skills(text)
    
    assert "Python" in extracted
    assert "Django" in extracted
    assert "PostgreSQL" in extracted
    assert "C++" in extracted
    assert "Java" not in extracted  # Ensure it doesn't match substring of JavaScript

# 5. Test Database Operations (using a temp database)
def test_database_lifecycle(tmp_path):
    db_file = str(tmp_path / "test_candidates.db")
    database.init_db(db_file)
    
    # Verify table is created and empty
    candidates = database.get_all_candidates(db_file)
    assert len(candidates) == 0
    
    # Insert candidate
    candidate_data = {
        "name": "Test Candidate",
        "email": "test@candidate.com",
        "phone": "03001234567",
        "filename": "test.pdf",
        "file_hash": "testhash123",
        "skills": ["Python", "SQL"],
        "education": ["BS CS"],
        "experience": ["Developer"],
        "years_experience": 2.0,
        "matched_skills": ["Python"],
        "missing_skills": ["SQL"],
        "match_score": 50.0,
        "extracted_text": "Test Resume text."
    }
    
    cand_id = database.insert_candidate(candidate_data, db_file)
    assert cand_id > 0
    
    # Get all candidates
    candidates = database.get_all_candidates(db_file)
    assert len(candidates) == 1
    assert candidates[0]["name"] == "Test Candidate"
    assert candidates[0]["match_score"] == 50.0
    
    # Get by ID
    cand = database.get_candidate_by_id(cand_id, db_file)
    assert cand is not None
    assert cand["email"] == "test@candidate.com"
    
    # Update candidate
    candidate_data["name"] = "Updated Name"
    database.update_candidate(cand_id, candidate_data, db_file)
    cand = database.get_candidate_by_id(cand_id, db_file)
    assert cand["name"] == "Updated Name"
    
    # Duplicate check
    duplicate = database.get_candidate_by_hash("testhash123", db_file)
    assert duplicate is not None
    assert duplicate["name"] == "Updated Name"
    
    # Delete candidate
    database.delete_candidate(cand_id, db_file)
    assert len(database.get_all_candidates(db_file)) == 0

# 6. Test Exporter Functionality
def test_exporter():
    mock_candidates = [
        {
            "name": "Alice",
            "email": "alice@test.com",
            "phone": "03001111111",
            "match_score": 80.0,
            "skills": ["Python", "SQL"],
            "matched_skills": ["Python"],
            "missing_skills": ["SQL"],
            "education": ["BS CS"],
            "experience": ["Engineer"],
            "years_experience": 3.0,
            "filename": "alice.pdf"
        }
    ]
    
    df = exporter.candidates_to_dataframe(mock_candidates)
    assert len(df) == 1
    assert df.loc[0, "Name"] == "Alice"
    assert df.loc[0, "Match Score (%)"] == 80.0
    
    csv_report = exporter.export_to_csv(df)
    assert "Alice" in csv_report
    assert "alice@test.com" in csv_report
    
    excel_bytes = exporter.export_to_excel(df)
    assert isinstance(excel_bytes, bytes)
    assert len(excel_bytes) > 0
