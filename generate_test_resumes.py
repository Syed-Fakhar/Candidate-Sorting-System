import fitz
import os

def create_resume_pdf(filename: str, content: list):
    doc = fitz.open()
    page = doc.new_page()
    
    # Starting coordinates for text insertion
    y = 50
    x = 50
    
    for section in content:
        # Increase size for title/headings
        if section.startswith("NAME:") or section.startswith("SUMMARY:") or section.startswith("SKILLS:") or section.startswith("EDUCATION:") or section.startswith("EXPERIENCE:"):
            font_size = 14
            text = section
        else:
            font_size = 10
            text = "  " + section
            
        page.insert_text((x, y), text, fontsize=font_size)
        y += font_size + 8  # Add padding
        
    os.makedirs("sample_resumes", exist_ok=True)
    doc.save(os.path.join("sample_resumes", filename))
    doc.close()
    print(f"Created sample_resumes/{filename}")

# Data for 3 mock resumes
resume_1 = [
    "NAME: Muhammad Usama",
    "CONTACT: muhammad.usama@email.com | +92 301 4455667",
    "SUMMARY: Dedicated developer looking for backend developer positions.",
    "SKILLS: Python, Django, SQL, Git, PostgreSQL, Docker",
    "EDUCATION: BS Software Engineering, FAST NUCES, 2021",
    "EXPERIENCE: Backend Software Engineer, DevTech Lab, 2021 - Present"
]

resume_2 = [
    "NAME: Ayesha Siddiqua",
    "CONTACT: ayesha.s@gmail.com | 0321-9988776",
    "SUMMARY: Frontend specialist passionate about clean UX and design patterns.",
    "SKILLS: React, JavaScript, TypeScript, HTML, CSS, Git, GitHub",
    "EDUCATION: BS Computer Science, Punjab University, 2022",
    "EXPERIENCE: Junior Frontend Web Developer, WebDesigners Ltd, 2022 - 2024"
]

resume_3 = [
    "NAME: Zain Raza",
    "CONTACT: zainraza@outlook.com | 03451122334",
    "SUMMARY: Experienced data engineer specializing in pipelines and machine learning.",
    "SKILLS: Python, SQL, Pandas, NumPy, Scikit-learn, Machine Learning, TensorFlow, Excel",
    "EDUCATION: MS Data Science, NUST University, 2023",
    "EXPERIENCE: Data Science Specialist, AnalyticsForce, 2023 - 2025"
]

if __name__ == "__main__":
    create_resume_pdf("muhammad_usama_resume.pdf", resume_1)
    create_resume_pdf("ayesha_siddiqua_cv.pdf", resume_2)
    create_resume_pdf("zain_raza_profile.pdf", resume_3)
