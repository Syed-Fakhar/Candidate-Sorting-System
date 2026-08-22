import re
import spacy
from typing import List, Dict, Any, Tuple

# Predefined standard skills list (easily extendable)
SKILLS_DICTIONARY = [
    "Python", "Java", "C++", "C#", "JavaScript", "TypeScript", "HTML", "CSS",
    "React", "Node.js", "Django", "Flask", "FastAPI", "SQL", "MySQL", "PostgreSQL",
    "MongoDB", "Git", "GitHub", "Docker", "AWS", "Azure", "Machine Learning",
    "Deep Learning", "NLP", "TensorFlow", "PyTorch", "Pandas", "NumPy",
    "Scikit-learn", "Power BI", "Excel", "Software Engineering", "Linux",
    "CI/CD", "Kubernetes", "NoSQL", "DevOps", "Agile", "Scrum"
]

# Load spacy model if available, fallback gracefully
nlp = None
try:
    nlp = spacy.load("en_core_web_sm")
except Exception:
    pass

def extract_email(text: str) -> str:
    """Extract email using regex."""
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    match = re.search(email_pattern, text)
    return match.group(0) if match else ""

def extract_phone(text: str) -> str:
    """
    Extract phone number using regex, supporting common Pakistani formats and generic ones:
    +92 300 1234567, 0300-1234567, 03001234567, etc.
    """
    # Regex designed to capture various formats:
    # +92 3XX XXXXXXX, 03XX-XXXXXXX, 03XXXXXXXX, +92-3XX-XXXXXXX
    phone_pattern = r'(?:\+92|0)[-\s]?3[0-9]{2}[-\s]?[0-9]{7}\b'
    match = re.search(phone_pattern, text)
    if match:
        return match.group(0).strip()
    
    # Generic backup regex for other common formats
    backup_pattern = r'\+?[0-9][0-9\-\s()]{7,15}[0-9]'
    match_backup = re.search(backup_pattern, text)
    return match_backup.group(0).strip() if match_backup else ""

def extract_name(text: str) -> str:
    """
    Extract candidate name from the beginning of the resume.
    Uses email-username mapping, line shape heuristics, and spaCy NER fallbacks.
    """
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    if not lines:
        return "Unknown"

    name_blacklist = [
        "resume", "curriculum vitae", "cv", "portfolio", "contact", "about me", "summary", 
        "page", "email", "projects", "skills", "languages", "education", "experience", 
        "hobbies", "activities", "certifications", "awards", "interests", "work", "profile",
        "calculator", "game", "phone", "university", "college", "school", "engineer", "developer", "designer"
    ]

    # Strategy 1: Email-Username matching (extremely robust for complex two-column layouts)
    email = extract_email(text)
    if email:
        username = email.split('@')[0]
        # Split username into alphabetic components
        parts = re.split(r'[^a-zA-Z]', username)
        parts = [p.lower() for p in parts if len(p) >= 3 and p.lower() not in ["gmail", "outlook", "yahoo", "mail", "info", "admin", "jobs"]]
        
        if parts:
            candidate_lines = []
            for idx, line in enumerate(lines[:35]):  # Scan header region (first 35 lines)
                line_clean = line.replace(",", "").replace("|", "").strip()
                # Skip email, URL lines
                if "@" in line_clean or "http" in line_clean.lower() or "/" in line_clean or "\\" in line_clean:
                    continue
                
                line_lower = line_clean.lower()
                # Check if contains any of the username name parts
                if any(part in line_lower for part in parts) and len(line_clean) < 45:
                    candidate_lines.append((idx, line_clean))
                    
            if candidate_lines:
                merged_parts = []
                last_idx = -2
                for idx, line in candidate_lines:
                    if idx == last_idx + 1:
                        merged_parts[-1] = merged_parts[-1] + " " + line
                    else:
                        merged_parts.append(line)
                    last_idx = idx
                
                # Check if the merged result looks like a valid name
                for candidate in merged_parts:
                    words = candidate.split()
                    if 2 <= len(words) <= 5 and not any(kw in candidate.lower() for kw in name_blacklist):
                        return candidate

    # Strategy 2: Check the first line directly. In 99% of resumes, the name is the first line.
    first_line = lines[0]
    first_line_lower = first_line.lower()
    if (not any(keyword in first_line_lower for keyword in name_blacklist) and
        "@" not in first_line and
        not any(c.isdigit() for c in first_line) and
        len(first_line) < 45 and
        2 <= len(first_line.split()) <= 4):
        return first_line

    # Strategy 3: Using spaCy NER on the first 3 lines as a fallback
    if nlp:
        header_text = "\n".join(lines[:3])
        doc = nlp(header_text)
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                name_candidate = ent.text.strip().replace("\n", " ")
                if (2 <= len(name_candidate.split()) <= 4 and 
                    not any(c.isdigit() for c in name_candidate) and
                    not any(kw in name_candidate.lower() for kw in name_blacklist) and
                    len(name_candidate) < 45):
                    return name_candidate

    # Strategy 4: Iterate through top lines with heuristics
    for line in lines[1:5]:
        line_lower = line.lower()
        if any(keyword in line_lower for keyword in name_blacklist):
            continue
        if "@" in line or any(c.isdigit() for c in line) or len(line) > 40:
            continue
        words = line.split()
        if 2 <= len(words) <= 4:
            return line

    return lines[0] if lines else "Unknown"

def extract_skills(text: str, custom_skills: List[str] = None) -> List[str]:
    """
    Extract predefined and custom skills using case-insensitive matching.
    """
    skills_list = custom_skills if custom_skills is not None else SKILLS_DICTIONARY
    extracted = set()
    text_lower = text.lower()
    
    # Match skills while checking word boundaries to prevent substring collisions (e.g., 'C' matching inside 'Cat')
    for skill in skills_list:
        skill_escaped = re.escape(skill.lower())
        # Standard skill boundary checks
        # For skills like C++, C#, .NET we need special boundary rules
        if skill.lower() in ["c++", "c#", ".net"]:
            pattern = r'(?:^|[\s,;:\(\)\{\}\[\]])' + skill_escaped + r'(?:$|[\s,;:\(\)\{\}\[\]\.\?\!])'
        else:
            pattern = r'\b' + skill_escaped + r'\b'
            
        if re.search(pattern, text_lower):
            extracted.add(skill)
            
    return sorted(list(extracted))

def extract_education(text: str) -> List[str]:
    """
    Extract education credentials, college/university names, and degrees.
    """
    education_keywords = [
        "university", "college", "institute", "school", "academy", "degree",
        "bachelor", "master", "phd", "doctorate", "diploma", "bs", "ms", "msc", "bsc", "b.s", "m.s"
    ]
    
    detected_education = []
    lines = text.split("\n")
    
    # Check lines that contain education keywords
    for line in lines:
        line_lower = line.lower()
        if any(kw in line_lower for kw in education_keywords):
            # Clean up line and save if it seems to represent a degree/institution
            if len(line.strip()) > 5 and len(line.strip()) < 150:
                detected_education.append(line.strip())
                
    # Group degrees
    degree_patterns = [
        r'\b(?:BS|BSc|B\.S|Bachelor|B\.Sc)\s+(?:of\s+)?(?:Computer Science|Software Engineering|Computer Engineering|Information Technology|IT|Science|Engineering|Arts)\b',
        r'\b(?:MS|MSc|M\.S|Master|M\.Sc)\s+(?:of\s+)?(?:Computer Science|Software Engineering|Computer Engineering|Information Technology|IT|Science|Engineering|Arts)\b',
        r'\b(?:PhD|Ph\.D|Doctor of Philosophy)\b'
    ]
    
    for pattern in degree_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        for match in matches:
            if match not in detected_education:
                detected_education.append(match.strip())
                
    return list(set(detected_education))[:5]  # Limit to top 5 detected entries

def extract_experience(text: str) -> Tuple[List[str], float]:
    """
    Extracts experience: potential job titles/companies and calculates estimated years of experience.
    """
    detected_roles = []
    years_of_experience = 0.0
    
    # Common job titles to search for
    common_roles = [
        "Software Engineer", "Developer", "Data Scientist", "Data Analyst", "Manager",
        "Consultant", "Intern", "Specialist", "Engineer", "Designer", "Administrator",
        "Team Lead", "Architect", "Analyst"
    ]
    
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    for line in lines:
        line_stripped = line.strip()
        if any(role.lower() in line_stripped.lower() for role in common_roles):
            if 5 < len(line_stripped) < 100:
                detected_roles.append(line_stripped)
                
    # Search for patterns indicating experience duration: "X years", "Y months", "2018 - 2021", etc.
    # Pattern for years: "3 years", "5+ years", "4+ Yrs" (restrict matching across newlines)
    years_pattern = r'\b(\d+(?:\.\d+)?)[ \t]*(?:\+)?[ \t]*(?:years?|yrs?)\b'
    matches = re.findall(years_pattern, text, re.IGNORECASE)
    if matches:
        try:
            # Take the maximum mentioned years of experience, capped at a realistic 50 years
            raw_max = max([float(m) for m in matches])
            if raw_max <= 50.0:
                years_of_experience = raw_max
        except ValueError:
            pass
            
    # Also attempt to parse date ranges (e.g. 2018 - 2022 or Jan 2018 to Present)
    # Skip lines that contain education keywords to avoid summing school history
    edu_filters = ["university", "college", "school", "degree", "bachelor", "master", "intermediate", "matric", "study", "education", "fsc", "ics", "hccs"]
    calculated_years = 0.0
    
    date_range_pattern = r'\b(19\d{2}|20\d{2})[ \t]*[-–to]+[ \t]*(19\d{2}|20\d{2}|present)\b'
    for line in lines:
        line_lower = line.lower()
        if any(edu_kw in line_lower for edu_kw in edu_filters):
            continue  # Skip education lines
            
        date_matches = re.findall(date_range_pattern, line, re.IGNORECASE)
        for start, end in date_matches:
            try:
                start_yr = float(start)
                if end.lower() == "present":
                    end_yr = 2026.0  # Use current year from context metadata
                else:
                    end_yr = float(end)
                diff = end_yr - start_yr
                if 0 < diff <= 45:
                    calculated_years += diff
            except ValueError:
                pass
            
    if calculated_years > years_of_experience and calculated_years <= 50.0:
        years_of_experience = round(calculated_years, 1)
        
    return list(set(detected_roles))[:5], years_of_experience

def extract_candidate_info(text: str, custom_skills: List[str] = None) -> Dict[str, Any]:
    """
    Orchestrates extraction of all candidate parameters from text.
    """
    name = extract_name(text)
    email = extract_email(text)
    phone = extract_phone(text)
    skills = extract_skills(text, custom_skills)
    education = extract_education(text)
    experience_roles, years_exp = extract_experience(text)
    
    return {
        "name": name,
        "email": email,
        "phone": phone,
        "skills": skills,
        "education": education,
        "experience": experience_roles,
        "years_experience": years_exp
    }
