import pandas as pd
import io
from typing import List, Dict, Any

def candidates_to_dataframe(candidates: List[Dict[str, Any]]) -> pd.DataFrame:
    """Converts a list of candidate dictionaries to a clean pandas DataFrame for export."""
    export_rows = []
    for rank, cand in enumerate(candidates, 1):
        row = {
            "Rank": rank,
            "Name": cand.get("name", ""),
            "Email": cand.get("email", ""),
            "Phone": cand.get("phone", ""),
            "Match Score (%)": cand.get("match_score", 0.0),
            "Skills Found": ", ".join(cand.get("skills", [])),
            "Matched Skills": ", ".join(cand.get("matched_skills", [])),
            "Missing Skills": ", ".join(cand.get("missing_skills", [])),
            "Education": "; ".join(cand.get("education", [])),
            "Experience Roles": "; ".join(cand.get("experience", [])),
            "Years of Experience": cand.get("years_experience", 0.0),
            "Filename": cand.get("filename", "")
        }
        export_rows.append(row)
        
    return pd.DataFrame(export_rows)

def export_to_csv(df: pd.DataFrame) -> str:
    """Exports candidate DataFrame to a CSV string."""
    return df.to_csv(index=False)

def export_to_excel(df: pd.DataFrame) -> bytes:
    """Exports candidate DataFrame to Excel bytes."""
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Candidates")
    return output.getvalue()
