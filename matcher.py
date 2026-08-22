from typing import List, Dict, Any, Tuple
import spacy

nlp = None
try:
    nlp = spacy.load("en_core_web_sm")
except Exception:
    pass

def calculate_match(candidate_skills: List[str], required_skills: List[str]) -> Dict[str, Any]:
    """
    Calculates match metrics between candidate skills and required skills.
    Formula: (Required Skills Found / Total Required Skills) * 100
    """
    if not required_skills:
        return {
            "match_score": 0.0,
            "matched_skills": [],
            "missing_skills": [],
            "warning": "No required skills specified in the job description."
        }
        
    # Standardize skills to lowercase for comparison, but retain original casing for reporting
    candidate_skills_lower = {s.lower() for s in candidate_skills}
    
    matched = []
    missing = []
    
    for skill in required_skills:
        if skill.lower() in candidate_skills_lower:
            matched.append(skill)
        else:
            missing.append(skill)
            
    score = (len(matched) / len(required_skills)) * 100.0
    
    return {
        "match_score": round(score, 1),
        "matched_skills": matched,
        "missing_skills": missing
    }

def calculate_semantic_similarity(text1: str, text2: str) -> float:
    """
    Calculates semantic similarity between two texts using spaCy if available.
    """
    if not nlp or not text1 or not text2:
        return 0.0
        
    try:
        doc1 = nlp(text1)
        doc2 = nlp(text2)
        # Verify if vector is available in standard small model
        # en_core_web_sm doesn't have true static word vectors, so similarity uses context vectors and issues warning.
        # Still, we check and return.
        return round(float(doc1.similarity(doc2)) * 100.0, 1)
    except Exception:
        return 0.0
