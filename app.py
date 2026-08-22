import streamlit as st
import pandas as pd
import os
import json
from datetime import datetime

# Import local modules
import pdf_reader
import extractor
import matcher
import database
import exporter
import utils

# Set page config
st.set_page_config(
    page_title="AI Resume Screening & Candidate Sorting System",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Database
DB_PATH = "data/candidates.db"
database.init_db(DB_PATH)

# Initialize Session State
if "required_skills" not in st.session_state:
    st.session_state.required_skills = ["Python", "SQL", "Git"]
if "job_description" not in st.session_state:
    st.session_state.job_description = "We are looking for a Software Engineer proficient in Python, SQL, and Git."

# Apply Custom Styling
st.markdown("""
<style>
    .metric-card {
        background-color: #f8f9fa;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        text-align: center;
        border-left: 5px solid #007bff;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #333;
    }
    .metric-label {
        font-size: 1rem;
        color: #666;
    }
    .disclaimer-box {
        background-color: #fff3cd;
        border-left: 6px solid #ffc107;
        padding: 15px;
        border-radius: 5px;
        font-size: 0.9rem;
        color: #856404;
        margin-bottom: 25px;
    }
</style>
""", unsafe_allow_html=True)

# ----------------- SIDEBAR -----------------
with st.sidebar:
    st.title("💼 Resume Screen AI")
    st.subheader("Candidate Sorting Assistant")
    
    st.markdown("---")
    
    # Navigation
    menu = st.radio(
        "Navigation",
        ["Dashboard & Analytics", "Job Description Setup", "Upload Resumes", "Candidate List", "Export Results", "About & Disclaimer"]
    )
    
    st.markdown("---")
    
    # Quick DB Stats
    candidates = database.get_all_candidates(DB_PATH)
    st.metric("Total Resumes in DB", len(candidates))
    
    # Quick demo load / clear options
    st.subheader("Quick Controls")
    if st.button("Load Demo Candidates", use_container_width=True):
        utils.load_demo_data(st.session_state.required_skills, DB_PATH)
        st.success("Loaded 5 demo candidates matched with current skills!")
        st.rerun()
        
    if st.button("Clear Candidate DB", type="secondary", use_container_width=True):
        database.clear_all_candidates(DB_PATH)
        st.warning("Database cleared successfully!")
        st.rerun()

# ----------------- PAGE 1: DASHBOARD & ANALYTICS -----------------
if menu == "Dashboard & Analytics":
    st.title("💼 Recruiter Dashboard & Analytics")
    st.subheader("Performance metrics and profile statistics of processed candidates")
    
    # Disclaimer
    st.markdown("""
    <div class="disclaimer-box">
        <strong>⚠️ Human-in-the-Loop AI Assistant:</strong> This application is an AI-assisted resume screening tool. Match scores are based on extracted resume information and job requirements and may contain errors. The score should not be used as the sole basis for employment decisions. A human recruiter must review candidates before making final decisions.
    </div>
    """, unsafe_allow_html=True)
    
    if not candidates:
        st.info("No candidates in the database. Paste a Job Description and Upload Resumes or Load Demo Candidates to begin!")
    else:
        # Calculate stats
        scores = [c["match_score"] for c in candidates]
        avg_score = sum(scores) / len(scores) if scores else 0.0
        max_score = max(scores) if scores else 0.0
        min_score = min(scores) if scores else 0.0
        top_candidate = candidates[0]["name"] if candidates else "N/A"
        
        above_80 = sum(1 for s in scores if s >= 80.0)
        above_60 = sum(1 for s in scores if s >= 60.0)
        
        # Display Key Cards
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Resumes", len(candidates))
        with col2:
            st.metric("Avg Match Score", f"{avg_score:.1f}%")
        with col3:
            st.metric("Top Candidate", top_candidate, f"Score: {max_score}%")
        with col4:
            st.metric("Candidates >= 60%", f"{above_60} / {len(candidates)}")
            
        st.markdown("---")
        
        col_charts_left, col_charts_right = st.columns(2)
        
        with col_charts_left:
            st.subheader("Match Score Distribution")
            df_scores = pd.DataFrame({"Match Score": scores})
            # Histogram
            st.bar_chart(df_scores["Match Score"].value_counts().sort_index())
            
        with col_charts_right:
            st.subheader("Top Match Scores")
            df_candidates = pd.DataFrame(candidates)
            st.bar_chart(data=df_candidates.head(10), x="name", y="match_score")
            
        st.markdown("---")
        st.subheader("Required Skills Prevalence")
        # Compute how often each required skill is found in candidates
        skill_counts = {}
        for skill in st.session_state.required_skills:
            skill_counts[skill] = 0
            
        for cand in candidates:
            for matched in cand.get("matched_skills", []):
                if matched in skill_counts:
                    skill_counts[matched] += 1
                    
        df_skills = pd.DataFrame(list(skill_counts.items()), columns=["Skill", "Candidates Count"])
        st.bar_chart(data=df_skills, x="Skill", y="Candidates Count")

# ----------------- PAGE 2: JOB DESCRIPTION SETUP -----------------
elif menu == "Job Description Setup":
    st.title("📝 Job Description & Required Skills")
    st.write("Configure the job description and custom skills required for this role.")
    
    # JD upload or paste
    st.subheader("Upload or Paste Job Description")
    uploaded_jd = st.file_uploader("Upload Job Description PDF or TXT file (Optional)", type=["pdf", "txt"])
    
    if uploaded_jd:
        try:
            if uploaded_jd.name.endswith(".pdf"):
                extracted_jd_text = pdf_reader.extract_text_from_pdf(uploaded_jd)
            else:
                extracted_jd_text = uploaded_jd.read().decode("utf-8", errors="ignore")
            st.session_state.job_description = extracted_jd_text
            st.success(f"Successfully loaded job description from {uploaded_jd.name}!")
        except Exception as e:
            st.error(f"Could not read job description: {str(e)}")
            
    jd_input = st.text_area(
        "Paste Job Description text:",
        value=st.session_state.job_description,
        height=250
    )
    
    st.session_state.job_description = jd_input
    
    col_actions1, col_actions2 = st.columns(2)
    with col_actions1:
        if st.button("Extract Skills from Job Description", use_container_width=True):
            # Parse skills from standard dictionary found in JD
            found_skills = extractor.extract_skills(jd_input)
            if found_skills:
                st.session_state.required_skills = found_skills
                st.success(f"Detected {len(found_skills)} skills: {', '.join(found_skills)}")
            else:
                st.warning("No skills matched the default skill dictionary in the job description text.")
                
    st.markdown("---")
    
    # Custom required skills editor
    st.subheader("Manage Required Skills")
    st.write("These skills will be used to score candidate resumes.")
    
    # Multi-select skills based on default list + any custom ones
    all_known_skills = sorted(list(set(extractor.SKILLS_DICTIONARY + st.session_state.required_skills)))
    selected_skills = st.multiselect(
        "Select/Edit Required Skills:",
        options=all_known_skills,
        default=st.session_state.required_skills
    )
    
    st.session_state.required_skills = selected_skills
    
    # Custom skill adder
    new_skill = st.text_input("Add a custom required skill (not listed above):").strip()
    if st.button("Add Custom Skill"):
        if new_skill and new_skill not in st.session_state.required_skills:
            st.session_state.required_skills.append(new_skill)
            st.success(f"Added custom skill: {new_skill}")
            st.rerun()
            
    # Save/Recalculate DB Match scores
    st.markdown("---")
    st.subheader("Recalculate Existing Candidates")
    st.write("If you updated the required skills, click below to recalculate matching scores for all profiles already in the database.")
    if st.button("Recalculate Match Scores for All Candidates", use_container_width=True):
        if not candidates:
            st.info("No candidates in the database to update.")
        else:
            updated_count = 0
            for cand in candidates:
                match_result = matcher.calculate_match(cand["skills"], st.session_state.required_skills)
                cand["matched_skills"] = match_result["matched_skills"]
                cand["missing_skills"] = match_result["missing_skills"]
                cand["match_score"] = match_result["match_score"]
                database.update_candidate(cand["id"], cand, DB_PATH)
                updated_count += 1
            st.success(f"Recalculated scores for {updated_count} candidates based on new skills: {', '.join(st.session_state.required_skills)}")
            st.rerun()

# ----------------- PAGE 3: UPLOAD RESUMES -----------------
elif menu == "Upload Resumes":
    st.title("📤 Upload Candidate Resumes")
    st.write("Upload one or multiple PDF resumes to screen them against the required skills.")
    
    # Displays active skills to search against
    st.markdown(f"**Current Required Skills for evaluation:** {', '.join(st.session_state.required_skills) if st.session_state.required_skills else 'None selected'}")
    
    # File uploader
    uploaded_files = st.file_uploader("Upload PDF Resumes", type=["pdf"], accept_multiple_files=True)
    
    if uploaded_files:
        if st.button("Extract and Process Resumes", type="primary", use_container_width=True):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            success_count = 0
            fail_count = 0
            failures = []
            
            total_files = len(uploaded_files)
            
            for idx, uploaded_file in enumerate(uploaded_files):
                filename = uploaded_file.name
                status_text.text(f"Processing resume {idx + 1} of {total_files}: {filename}")
                
                try:
                    # Read bytes
                    pdf_bytes = uploaded_file.read()
                    file_hash = utils.calculate_file_hash(pdf_bytes)
                    
                    # Duplicate check
                    duplicate = database.get_candidate_by_hash(file_hash, DB_PATH)
                    if duplicate:
                        # Skip or allow processing
                        failures.append((filename, "Duplicate: Candidate resume already uploaded."))
                        fail_count += 1
                        progress_bar.progress((idx + 1) / total_files)
                        continue
                        
                    # Extract text
                    raw_text = pdf_reader.extract_text_from_pdf(pdf_bytes)
                    if not raw_text.strip():
                        failures.append((filename, "Empty or non-extractable text."))
                        fail_count += 1
                        progress_bar.progress((idx + 1) / total_files)
                        continue
                        
                    # Extract candidate details
                    cand_info = extractor.extract_candidate_info(raw_text, extractor.SKILLS_DICTIONARY + st.session_state.required_skills)
                    
                    # Match score
                    match_result = matcher.calculate_match(cand_info["skills"], st.session_state.required_skills)
                    
                    # Combine all
                    candidate_record = {
                        "name": cand_info["name"],
                        "email": cand_info["email"],
                        "phone": cand_info["phone"],
                        "filename": filename,
                        "file_hash": file_hash,
                        "skills": cand_info["skills"],
                        "education": cand_info["education"],
                        "experience": cand_info["experience"],
                        "years_experience": cand_info["years_experience"],
                        "matched_skills": match_result["matched_skills"],
                        "missing_skills": match_result["missing_skills"],
                        "match_score": match_result["match_score"],
                        "extracted_text": raw_text
                    }
                    
                    # Save to DB
                    database.insert_candidate(candidate_record, DB_PATH)
                    success_count += 1
                    
                except Exception as e:
                    failures.append((filename, f"Processing Error: {str(e)}"))
                    fail_count += 1
                    
                progress_bar.progress((idx + 1) / total_files)
                
            status_text.text("Finished processing!")
            
            # Show summary
            if success_count > 0:
                st.success(f"{success_count} resumes processed successfully.")
            if fail_count > 0:
                st.warning(f"{fail_count} resumes failed/skipped. Details below:")
                for name, reason in failures:
                    st.write(f"- **{name}**: {reason}")
                    
            st.balloons()

# ----------------- PAGE 4: CANDIDATE LIST -----------------
elif menu == "Candidate List":
    st.title("👥 Candidate Match Results")
    st.write("Browse, search, filter, and view detailed profiles for all candidates.")
    
    if not candidates:
        st.info("No candidate profiles available. Upload resumes or load demo candidates to see results.")
    else:
        # SEARCH AND FILTERS PANEL
        with st.expander("🔍 Search and Filters", expanded=True):
            col_f1, col_f2, col_f3 = st.columns(3)
            with col_f1:
                search_query = st.text_input("Search by Name, Email, or Education:")
            with col_f2:
                # Skill filters
                all_candidate_skills = sorted(list(set(s for c in candidates for s in c.get("skills", []))))
                filter_skills = st.multiselect("Filter by Skills Found:", options=all_candidate_skills)
            with col_f3:
                # Score range slider
                score_range = st.slider("Match Score Range (%):", 0.0, 100.0, (0.0, 100.0))
                
            col_f4, col_f5 = st.columns(2)
            with col_f4:
                sort_option = st.selectbox(
                    "Sort Candidates By:",
                    ["Highest Score", "Lowest Score", "Name A-Z", "Name Z-A", "Years of Experience"]
                )
            with col_f5:
                # Filter by Min Years of Experience
                min_experience = st.number_input("Minimum Years of Experience:", min_value=0.0, max_value=30.0, value=0.0, step=0.5)

        # Apply search and filters
        filtered_candidates = []
        for cand in candidates:
            # Match search text
            if search_query:
                q = search_query.lower()
                name_match = q in cand["name"].lower()
                email_match = q in cand["email"].lower()
                edu_match = any(q in edu.lower() for edu in cand["education"])
                if not (name_match or email_match or edu_match):
                    continue
                    
            # Match skills filter
            if filter_skills:
                cand_skills_lower = {s.lower() for s in cand["skills"]}
                if not all(fs.lower() in cand_skills_lower for fs in filter_skills):
                    continue
                    
            # Match score range
            score = cand["match_score"]
            if not (score_range[0] <= score <= score_range[1]):
                continue
                
            # Match min experience
            if cand["years_experience"] < min_experience:
                continue
                
            filtered_candidates.append(cand)
            
        if sort_option == "Highest Score":
            filtered_candidates.sort(key=lambda x: (x["match_score"], x["years_experience"]), reverse=True)
        elif sort_option == "Lowest Score":
            filtered_candidates.sort(key=lambda x: x["match_score"])
        elif sort_option == "Name A-Z":
            filtered_candidates.sort(key=lambda x: x["name"].lower())
        elif sort_option == "Name Z-A":
            filtered_candidates.sort(key=lambda x: x["name"].lower(), reverse=True)
        elif sort_option == "Years of Experience":
            filtered_candidates.sort(key=lambda x: x["years_experience"], reverse=True)
            
        # Results count
        st.write(f"Showing **{len(filtered_candidates)}** profiles:")
        
        # Display candidate profiles in a clean overview grid, and a sidebar detail selector
        col_list, col_detail = st.columns([1, 1])
        
        with col_list:
            st.subheader("Overview")
            for idx, cand in enumerate(filtered_candidates, 1):
                # Color code match scores
                score = cand["match_score"]
                if score >= 80:
                    badge_color = "green"
                elif score >= 50:
                    badge_color = "orange"
                else:
                    badge_color = "red"
                    
                st.markdown(f"""
                <div style="padding: 10px; border-radius: 5px; border: 1px solid #ddd; margin-bottom: 10px; background-color: white;">
                    <span style="float: right; font-weight: bold; color: {badge_color}; font-size: 1.1rem;">{score}% Match</span>
                    <strong>{cand['name']}</strong><br/>
                    <small>📧 {cand['email']} | 📞 {cand['phone']}</small><br/>
                    <small>📂 Filename: {cand['filename']}</small>
                </div>
                """, unsafe_allow_html=True)
                
            # Add simple selection
            selected_name = st.selectbox(
                "Select a candidate to view complete profile:",
                options=[c["name"] for c in filtered_candidates] if filtered_candidates else ["None"]
            )
            
        with col_detail:
            st.subheader("Candidate Profile Details")
            selected_cand = next((c for c in filtered_candidates if c["name"] == selected_name), None)
            
            if selected_cand:
                # Progress bar score
                st.progress(selected_cand["match_score"] / 100.0)
                st.markdown(f"**Match Rating:** `{selected_cand['match_score']}%` score based on {len(selected_cand['matched_skills'])} of {len(selected_cand['matched_skills']) + len(selected_cand['missing_skills'])} required skills found.")
                
                st.markdown(f"### {selected_cand['name']}")
                st.markdown(f"**Email:** {selected_cand['email']}")
                st.markdown(f"**Phone:** {selected_cand['phone']}")
                st.markdown(f"**Resume File:** `{selected_cand['filename']}`")
                st.markdown(f"**Estimated Experience:** {selected_cand['years_experience']} Years")
                
                st.markdown("#### Skills Extracted")
                st.write(", ".join(selected_cand["skills"]) if selected_cand["skills"] else "None detected")
                
                col_m1, col_m2 = st.columns(2)
                with col_m1:
                    st.markdown("💚 **Matched Skills**")
                    st.write(", ".join(selected_cand["matched_skills"]) if selected_cand["matched_skills"] else "None")
                with col_m2:
                    st.markdown("❤️ **Missing Skills**")
                    st.write(", ".join(selected_cand["missing_skills"]) if selected_cand["missing_skills"] else "None")
                    
                st.markdown("#### Education Info")
                for edu in selected_cand["education"]:
                    st.write(f"- {edu}")
                if not selected_cand["education"]:
                    st.write("No education records found.")
                    
                st.markdown("#### Professional Positions / History")
                for exp in selected_cand["experience"]:
                    st.write(f"- {exp}")
                if not selected_cand["experience"]:
                    st.write("No work experience details found.")
                    
                with st.expander("📝 View Raw Extracted Resume Text"):
                    st.text_area("Extracted Plain Text", value=selected_cand["extracted_text"], height=300, disabled=True)
                    
                # Delete Candidate Option
                if st.button("Delete Candidate Profile", type="secondary"):
                    database.delete_candidate(selected_cand["id"], DB_PATH)
                    st.success(f"Candidate {selected_cand['name']} removed successfully.")
                    st.rerun()

# ----------------- PAGE 5: EXPORT RESULTS -----------------
elif menu == "Export Results":
    st.title("📥 Export Profiles & Data")
    st.write("Generate and download candidate list screening reports in Excel and CSV formats.")
    
    if not candidates:
        st.info("No candidates in the database to export. Upload resumes or load demo candidates to begin!")
    else:
        df = exporter.candidates_to_dataframe(candidates)
        st.write("### Preview Report Table:")
        st.dataframe(df)
        
        col_exp1, col_exp2 = st.columns(2)
        with col_exp1:
            csv_data = exporter.export_to_csv(df)
            st.download_button(
                label="📥 Download CSV Report",
                data=csv_data,
                file_name="resume_screen_report.csv",
                mime="text/csv",
                use_container_width=True
            )
            
        with col_exp2:
            excel_bytes = exporter.export_to_excel(df)
            st.download_button(
                label="📥 Download Excel Report (.xlsx)",
                data=excel_bytes,
                file_name="resume_screen_report.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )

# ----------------- PAGE 6: ABOUT & DISCLAIMER -----------------
elif menu == "About & Disclaimer":
    st.title("ℹ️ About the Resume Screening System")
    st.markdown("""
    ### AI Resume Screening & Candidate Sorting System
    **Intelligent resume analysis and job matching assistant.**
    
    #### How it Works:
    1. **Text Extraction:** Using `PyMuPDF` (`fitz`), plain text is extracted page by page from the uploaded resume.
    2. **Details Parsing:** Custom regex routines extract contact information (phone, email) while heuristics pull out names and education credentials.
    3. **Skill Verification:** Evaluates candidate skills against the required job description skills.
    4. **Score Evaluation:** Computes the percentage overlap matching:
       $$Match\\ Score = \\frac{Required\\ Skills\\ Found}{Total\\ Required\\ Skills} \\times 100$$
    5. **Database Storage:** Saves results securely to a local SQLite database file (`data/candidates.db`).
    
    #### ⚠️ Important Limitations Disclaimer:
    This application is an AI-assisted resume screening tool. Match scores are based on extracted resume information and job requirements and may contain errors. The score should not be used as the sole basis for employment decisions. A human recruiter must review candidates before making final decisions.
    
    Specific cases that might cause extraction or match deviations include:
    - Non-standard fonts, scanning layers, or multi-column PDF layouts.
    - Missing contact blocks or uncommon formatting in education and degree headers.
    - Abbreviations or synonym mismatches (e.g., 'JS' vs 'JavaScript'). We recommend verifying missing skills manually.
    
    #### Privacy Policy:
    All files are processed **locally** on your computer. Resume files, extracted strings, and database candidate lists are not transmitted to any online servers or third-party paid AI APIs.
    """)
