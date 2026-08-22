# AI Resume Screening & Candidate Sorting System

An intelligent resume analysis and job matching assistant built entirely in Python. It parses candidate profiles from PDF documents, extracts relevant info (names, contacts, skills, education, and experiences), calculates how they match a job description, and provides a beautiful dashboard to search, filter, and export the sorted list of candidates.

## 🚀 Features
- **PDF Resume Reader**: Reads multi-page PDF resumes using PyMuPDF (`fitz`).
- **Details Extraction**: Uses NLP heuristics and Regex to extract candidate's name, email, Pakistani/international phone formats, education credentials, and work history.
- **Dynamic Matching Engine**: Compares candidates' extracted skills against job description requirements using case-insensitive set overlaps.
- **Recruiter Dashboard**: Modern, clean Streamlit interface with metric cards, distribution charts, and a search/filter engine (filter by minimum score, skills, or experience).
- **Candidate Profiles**: View complete parsed profiles alongside the full extracted raw resume text.
- **Reporting & Export**: Seamlessly export candidate details to **Excel (.xlsx)** or **CSV** formats using Pandas and openpyxl.
- **Duplicate Prevention**: Hashes uploads to automatically prevent importing duplicate resumes.
- **Demo Mode**: Includes pre-loaded candidate dataset to immediately test sorting, filtering, and charts.

---

## 🛠️ Technology Stack
- **Frontend**: Streamlit
- **PDF Extraction**: PyMuPDF (`fitz`)
- **Regular Expressions**: `re` (for Email/Phone extraction)
- **Basic NLP**: `spaCy` (for Named Entity Recognition fallback)
- **Data Tables**: `pandas`
- **Excel Writer**: `openpyxl`
- **Database**: SQLite3
- **Testing**: PyTest

---

## 📁 Project Architecture & Directory Structure
```
ai_resume_screening/
│
├── app.py                # Main Streamlit dashboard application
├── pdf_reader.py         # PyMuPDF parser to read and extract text from PDFs
├── extractor.py          # Regex/Rules-based information extraction logic
├── matcher.py            # Skill overlap calculations and matching algorithms
├── database.py           # SQLite database persistence layer
├── exporter.py           # Excel and CSV export helpers
├── utils.py              # File hashing and Mock/Demo candidate generation
├── requirements.txt      # Required python dependencies list
├── README.md             # Project user guide
│
├── data/                 # Directory containing the SQLite candidates.db database
└── tests/                # Test suite
    └── test_system.py    # Automated test cases
```

---

## 💻 Installation & Setup

### 1. Set Up Virtual Environment (Recommended)
Open your terminal (PowerShell, Command Prompt, or Bash) in the project workspace:
```bash
python -m venv venv
```
Activate the virtual environment:
- **Windows (PowerShell)**:
  ```powershell
  .\venv\Scripts\Activate.ps1
  ```
- **Windows (CMD)**:
  ```cmd
  .\venv\Scripts\activate.bat
  ```
- **macOS/Linux**:
  ```bash
  source venv/bin/activate
  ```

### 2. Install Project Dependencies
Run the command:
```bash
pip install -r requirements.txt
```

### 3. Install Optional spaCy Language Model (for Named Entity Recognition)
```bash
python -m spacy download en_core_web_sm
```

---

## 🖥️ How to Run the Application
Start the Streamlit application:
```bash
streamlit run app.py
```
This will open the Recruiter Dashboard in your default web browser (typically at `http://localhost:8501`).

---

## 📝 How Matching Works
The matching system computes overlap scores based on required job skills:

$$\text{Match Score} = \left(\frac{\text{Required Skills Found}}{\text{Total Required Skills}}\right) \times 100$$

*Example*:
- **Job Requirements**: Python, SQL, Django, Git (Total: 4)
- **Resume Extracted Skills**: Python, SQL, Git, React (Required found: 3)
- **Calculation**: $\frac{3}{4} \times 100 = 75\%$

---

## 🧪 Running Automated Tests
Run the test suite using pytest to ensure matching, extraction, and database persistence are fully operational:
```bash
pytest tests/
```

---

## ⚠️ Important Limitations Disclaimer
This application is an AI-assisted resume screening tool. Match scores are based on extracted resume information and job requirements and may contain errors. The score should not be used as the sole basis for employment decisions. A human recruiter must review candidates before making final decisions.
