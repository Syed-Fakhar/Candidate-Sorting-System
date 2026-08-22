import hashlib
from datetime import datetime
from typing import Dict, Any, List
from database import insert_candidate, clear_all_candidates

def calculate_file_hash(file_bytes: bytes) -> str:
    """Calculates the SHA256 hash of a file's bytes to detect duplicates."""
    return hashlib.sha256(file_bytes).hexdigest()

def get_demo_candidates() -> List[Dict[str, Any]]:
    """Returns a list of mock candidates for demo mode."""
    return [
        {
            "name": "Ahmed Ali",
            "email": "ahmed.ali@example.com",
            "phone": "0300-1234567",
            "filename": "ahmed_ali_resume.pdf",
            "file_hash": "mock_hash_ahmed_123",
            "skills": ["Python", "SQL", "Git", "Docker", "Pandas", "NumPy"],
            "education": ["BS Computer Science - NUST University (2020)"],
            "experience": ["Software Engineer at TechCorp", "Intern at CodeSoft"],
            "years_experience": 3.5,
            "matched_skills": [],
            "missing_skills": [],
            "match_score": 0.0,
            "extracted_text": "Ahmed Ali\nEmail: ahmed.ali@example.com\nPhone: 0300-1234567\nEducation:\nBS Computer Science - NUST University (2020)\nSkills: Python, SQL, Git, Docker, Pandas, NumPy\nExperience:\nSoftware Engineer at TechCorp (2021-Present)\nIntern at CodeSoft (2020-2021)",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S") + " (Demo Data)"
        },
        {
            "name": "Sana Khan",
            "email": "sana.khan@example.com",
            "phone": "+92 321 9876543",
            "filename": "sana_khan_cv.pdf",
            "file_hash": "mock_hash_sana_456",
            "skills": ["Java", "C++", "HTML", "CSS", "SQL", "Git"],
            "education": ["BSc Computer Engineering - UET Lahore (2019)"],
            "experience": ["Associate Developer at DevSystems"],
            "years_experience": 2.0,
            "matched_skills": [],
            "missing_skills": [],
            "match_score": 0.0,
            "extracted_text": "Sana Khan\nEmail: sana.khan@example.com\nPhone: +92 321 9876543\nEducation:\nBSc Computer Engineering - UET Lahore (2019)\nSkills: Java, C++, HTML, CSS, SQL, Git\nExperience:\nAssociate Developer at DevSystems (2020-2022)",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S") + " (Demo Data)"
        },
        {
            "name": "Zainab Fatima",
            "email": "zainab.f@example.com",
            "phone": "03335551212",
            "filename": "zainab_fatima_resume.pdf",
            "file_hash": "mock_hash_zainab_789",
            "skills": ["Python", "Django", "Flask", "React", "PostgreSQL", "Git", "GitHub"],
            "education": ["MS Computer Science - FAST NU (2022)"],
            "experience": ["Full Stack Engineer at WebSolutions", "Junior Python Developer"],
            "years_experience": 4.0,
            "matched_skills": [],
            "missing_skills": [],
            "match_score": 0.0,
            "extracted_text": "Zainab Fatima\nEmail: zainab.f@example.com\nPhone: 03335551212\nEducation:\nMS Computer Science - FAST NU (2022)\nSkills: Python, Django, Flask, React, PostgreSQL, Git, GitHub\nExperience:\nFull Stack Engineer at WebSolutions (2022-Present)\nJunior Python Developer (2021-2022)",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S") + " (Demo Data)"
        },
        {
            "name": "Hamza Yusuf",
            "email": "hamza.yusuf@example.com",
            "phone": "0345-4443333",
            "filename": "hamza_y_resume.pdf",
            "file_hash": "mock_hash_hamza_101",
            "skills": ["Machine Learning", "Deep Learning", "Python", "TensorFlow", "PyTorch", "Scikit-learn"],
            "education": ["BS Software Engineering - COMSATS (2021)"],
            "experience": ["AI Research Engineer at FutureLabs"],
            "years_experience": 1.5,
            "matched_skills": [],
            "missing_skills": [],
            "match_score": 0.0,
            "extracted_text": "Hamza Yusuf\nEmail: hamza.yusuf@example.com\nPhone: 0345-4443333\nEducation:\nBS Software Engineering - COMSATS (2021)\nSkills: Machine Learning, Deep Learning, Python, TensorFlow, PyTorch, Scikit-learn\nExperience:\nAI Research Engineer at FutureLabs (2021-Present)",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S") + " (Demo Data)"
        },
        {
            "name": "John Doe",
            "email": "johndoe@example.com",
            "phone": "0312-7778888",
            "filename": "john_doe_cv.pdf",
            "file_hash": "mock_hash_john_202",
            "skills": ["Excel", "Power BI", "SQL"],
            "education": ["BBA - IBA Karachi (2018)"],
            "experience": ["Data Analyst at BizGroup"],
            "years_experience": 5.0,
            "matched_skills": [],
            "missing_skills": [],
            "match_score": 0.0,
            "extracted_text": "John Doe\nEmail: johndoe@example.com\nPhone: 0312-7778888\nEducation:\nBBA - IBA Karachi (2018)\nSkills: Excel, Power BI, SQL\nExperience:\nData Analyst at BizGroup (2018-2023)",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S") + " (Demo Data)"
        }
    ]

def load_demo_data(required_skills: List[str], db_path: str = "data/candidates.db") -> None:
    """Clears candidate database and loads the demo data matched against current required skills."""
    from matcher import calculate_match
    
    clear_all_candidates(db_path)
    demo_cands = get_demo_candidates()
    
    for cand in demo_cands:
        # Match candidate skills against current active job description requirements
        match_result = calculate_match(cand["skills"], required_skills)
        cand["matched_skills"] = match_result["matched_skills"]
        cand["missing_skills"] = match_result["missing_skills"]
        cand["match_score"] = match_result["match_score"]
        insert_candidate(cand, db_path)
