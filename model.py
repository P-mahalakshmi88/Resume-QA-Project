# # model.py
# import re
# import pytesseract
# import pdfplumber
# import fitz  # PyMuPDF
# from pdf2image import convert_from_path

# # ------------------ PDF extraction functions ------------------
# def extract_pdf_pdfplumber(path):
#     text = ""
#     with pdfplumber.open(path) as pdf:
#         for p in pdf.pages:
#             t = p.extract_text()
#             if t:
#                 text += t + "\n"
#     return text

# def extract_pdf_pymupdf(path):
#     doc = fitz.open(path)
#     text = ""
#     for page in doc:
#         text += page.get_text("text") + "\n"
#     return text

# def extract_pdf_ocr(path, dpi=300):
#     pages = convert_from_path(path, dpi=dpi)
#     text = ""
#     for page in pages:
#         txt = pytesseract.image_to_string(page)
#         text += txt + "\n"
#     return text

# def extract_text_best(path, min_words_threshold=10, debug=False):
#     t = extract_pdf_pdfplumber(path)
#     if len(t.split()) >= min_words_threshold:
#         return t, "pdfplumber"

#     t2 = extract_pdf_pymupdf(path)
#     if len(t2.split()) >= min_words_threshold:
#         return t2, "pymupdf"

#     t3 = extract_pdf_ocr(path)
#     return t3, "ocr"

# # ------------------ Section Synonyms ------------------
# SECTION_SYNONYMS = {
#     "summary": ["summary", "profile summary", "professional summary", "executive summary"],
#     "career objective": ["career objective", "objective"],
#     "experience": ["experience", "work experience", "professional experience", "training", "internship"],
#     "skills": ["skills", "technical skills", "skill set"],
#     "education": ["education", "academic background", "studies"],
#     "project": ["project", "projects", "project work", "academic projects", "major projects"],
#     "achievements": ["achievements", "accomplishments"],
#     "certifications": ["certifications", "certificates"],
# }

# # ------------------ Contact + Name Extractor ------------------
# def extract_contact_info_and_name(text):
#     contacts = {}
#     lines = [l.strip() for l in text.splitlines() if l.strip()]

#     for l in lines:
#         if not re.search(r'(objective|resume|curriculum vitae|contact|skills|education|experience|projects|summary)', l, re.I):
#             contacts["name"] = l
#             break

#     email_match = re.search(r'[\w\.-]+@[\w\.-]+', text)
#     if email_match:
#         contacts["gmail"] = email_match.group()

#     phone_match = re.search(r'(\+?\d{1,3}[-\s]?)?\d{10}', text)
#     if phone_match:
#         contacts["phonenumber"] = phone_match.group()

#     linkedin_match = re.search(r'(https?://)?(www\.)?linkedin\.com/[^\s]+', text, re.I)
#     if linkedin_match:
#         contacts["linkedin"] = linkedin_match.group()

#     github_match = re.search(r'(https?://)?(www\.)?github\.com/[^\s]+', text, re.I)
#     if github_match:
#         contacts["github"] = github_match.group()

#     return contacts

# # ------------------ Remove Contact Lines ------------------
# def remove_contact_lines(text):
#     cleaned_lines = []
#     for line in text.splitlines():
#         line_clean = line.strip()
#         if re.search(r'[\w\.-]+@[\w\.-]+', line_clean):
#             continue
#         if re.search(r'(\+?\d{1,3}[-\s]?)?\d{10}', line_clean):
#             continue
#         if re.search(r'linkedin\.com', line_clean, re.I):
#             continue
#         if re.search(r'github\.com', line_clean, re.I):
#             continue
#         cleaned_lines.append(line_clean)
#     return "\n".join(cleaned_lines)

# # ------------------ Section Extractor ------------------
# def extract_section_lines_from_text(text, section_names, next_sections=None, ignore_lines=[]):
#     if next_sections is None:
#         next_sections = sum(SECTION_SYNONYMS.values(), [])

#     lines = [l.strip() for l in text.splitlines() if l.strip()]
#     section_lines = []
#     capture = False

#     for line in lines:
#         if any(il.lower() in line.lower() for il in ignore_lines):
#             continue

#         line_clean = re.sub(r'^[•\-\*\u2022\d\.\)]+', '', line).strip()
#         line_clean = re.sub(r'[:\-]+$', '', line_clean).strip()

#         if any(re.fullmatch(rf'{re.escape(sn)}', line_clean, flags=re.I) for sn in section_names):
#             capture = True
#             continue
#         if any(re.search(rf'\b{re.escape(sn)}\b', line_clean, flags=re.I) for sn in section_names):
#             capture = True
#             continue

#         if capture:
#             if any(re.search(rf'\b{re.escape(ns)}\b', line_clean, flags=re.I) for ns in next_sections):
#                 break
#             section_lines.append(line_clean)

#     return section_lines if section_lines else None

# # ------------------ Resume Processing ------------------
# def process_resume(path):
#     text, method = extract_text_best(path)
#     contacts = extract_contact_info_and_name(text)
#     text_cleaned = remove_contact_lines(text)
#     ignore_lines = [contacts["name"]] if "name" in contacts else []

#     sections = {}
#     for sec, synonyms in SECTION_SYNONYMS.items():
#         sections[sec] = extract_section_lines_from_text(text_cleaned, synonyms, ignore_lines=ignore_lines)

#     return text, contacts, sections

# # ------------------ Q&A Bot ------------------
# def answer_question(q, contacts, sections):
#     q_low = q.lower()

#     if "name" in q_low and "name" in contacts:
#         return f"Name: {contacts['name']}"

#     if "linkedin" in q_low and "linkedin" in contacts:
#         return f"LinkedIn: {contacts['linkedin']}"
#     if "github" in q_low and "github" in contacts:
#         return f"GitHub: {contacts['github']}"
#     if ("gmail" in q_low or "email" in q_low) and "gmail" in contacts:
#         return f"Gmail: {contacts['gmail']}"
#     if ("phone" in q_low or "mobile" in q_low) and "phonenumber" in contacts:
#         return f"Phone: {contacts['phonenumber']}"

#     for sec, synonyms in SECTION_SYNONYMS.items():
#         if any(word in q_low for word in synonyms):
#             if sections.get(sec):
#                 matched_word = [word for word in synonyms if word in q_low]
#                 heading = matched_word[0].title() if matched_word else sec.title()
#                 return f"{heading}:\n" + "\n".join(f"- {x}" for x in sections[sec])
#             else:
#                 return f"No {sec} found in the resume."

#     return "Sorry, I could not find the answer to that question."

import re
import pytesseract
import pdfplumber
import fitz  # PyMuPDF
from pdf2image import convert_from_path

# ------------------ PDF extraction functions ------------------
def extract_pdf_pdfplumber(path):
    text = ""
    with pdfplumber.open(path) as pdf:
        for p in pdf.pages:
            t = p.extract_text()
            if t:
                text += t + "\n"
    return text

def extract_pdf_pymupdf(path):
    doc = fitz.open(path)
    text = ""
    for page in doc:
        text += page.get_text("text") + "\n"
    return text

def extract_pdf_ocr(path, dpi=300):
    pages = convert_from_path(path, dpi=dpi)
    text = ""
    for page in pages:
        txt = pytesseract.image_to_string(page)
        text += txt + "\n"
    return text

def extract_text_best(path, min_words_threshold=10, debug=False):
    """Try pdfplumber -> PyMuPDF -> OCR to extract text"""
    t = extract_pdf_pdfplumber(path)
    if debug: print("pdfplumber words:", len(t.split()))
    if len(t.split()) >= min_words_threshold: return t, "pdfplumber"

    t2 = extract_pdf_pymupdf(path)
    if debug: print("pymupdf words:", len(t2.split()))
    if len(t2.split()) >= min_words_threshold: return t2, "pymupdf"

    t3 = extract_pdf_ocr(path)
    if debug: print("ocr words:", len(t3.split()))
    return t3, "ocr"

# ------------------ Section Synonyms ------------------
SECTION_SYNONYMS = {
    "summary": ["summary", "profile summary", "professional summary", "executive summary"],
    "career objective": ["career objective", "objective"],
    "experience": ["experience", "work experience", "professional experience", "training", "internship"],
    "skills": ["skills", "technical skills", "skill set"],
    "education": ["education", "academic background", "studies"],
    "project": ["project", "projects", "project work", "academic projects", "major projects"],
    "achievements": ["achievements", "accomplishments"],
    "certifications": ["certifications", "certificates"],
}

# ------------------ Contact + Name Extractor ------------------
def extract_contact_info_and_name(text):
    contacts = {}
    lines = [l.strip() for l in text.splitlines() if l.strip()]

    # Name = first reasonable line
    for l in lines:
        if not re.search(r'(objective|resume|curriculum vitae|contact|skills|education|experience|projects|summary)', l, re.I):
            contacts["name"] = l
            break

    # Email
    email_match = re.search(r'[\w\.-]+@[\w\.-]+', text)
    if email_match: contacts["gmail"] = email_match.group()

    # Phone
    phone_match = re.search(r'(\+?\d{1,3}[-\s]?)?\d{10}', text)
    if phone_match: contacts["phonenumber"] = phone_match.group()

    # LinkedIn
    linkedin_match = re.search(r'(https?://)?(www\.)?linkedin\.com/[^\s]+', text, re.I)
    if linkedin_match: contacts["linkedin"] = linkedin_match.group()

    # GitHub
    github_match = re.search(r'(https?://)?(www\.)?github\.com/[^\s]+', text, re.I)
    if github_match: contacts["github"] = github_match.group()

    return contacts

# ------------------ Remove Contact Lines ------------------
def remove_contact_lines(text):
    cleaned_lines = []
    for line in text.splitlines():
        line_clean = line.strip()
        if re.search(r'[\w\.-]+@[\w\.-]+', line_clean): continue
        if re.search(r'(\+?\d{1,3}[-\s]?)?\d{10}', line_clean): continue
        if re.search(r'linkedin\.com', line_clean, re.I): continue
        if re.search(r'github\.com', line_clean, re.I): continue
        cleaned_lines.append(line_clean)
    return "\n".join(cleaned_lines)

# ------------------ Section Extractor ------------------
def extract_section_lines_from_text(text, section_names, next_sections=None, ignore_lines=[]):
    if next_sections is None:
        next_sections = sum(SECTION_SYNONYMS.values(), [])

    lines = [l.strip() for l in text.splitlines() if l.strip()]
    section_lines = []
    capture = False

    for line in lines:
        if any(il.lower() in line.lower() for il in ignore_lines): continue

        line_clean = re.sub(r'^[•\-\*\u2022\d\.\)]+', '', line).strip()
        line_clean = re.sub(r'[:\-]+$', '', line_clean).strip()

        if any(re.fullmatch(rf'{re.escape(sn)}', line_clean, flags=re.I) for sn in section_names): capture = True; continue
        if any(re.search(rf'\b{re.escape(sn)}\b', line_clean, flags=re.I) for sn in section_names): capture = True; continue

        if capture:
            if any(re.search(rf'\b{re.escape(ns)}\b', line_clean, flags=re.I) for ns in next_sections): break
            section_lines.append(line_clean)

    if not section_lines and any(sn.lower() in ["summary", "profile summary", "professional summary"] for sn in section_names):
        section_lines = [l for l in lines if l.strip() not in ignore_lines][:5]

    return section_lines if section_lines else None

# ------------------ Process Resume (Flask-friendly) ------------------
def process_resume(filepath):
    text, method = extract_text_best(filepath, debug=False)
    contacts = extract_contact_info_and_name(text)
    text_cleaned = remove_contact_lines(text)

    # Extract all sections
    sections = {}
    ignore_lines = [contacts.get("name", "")]
    for sec, synonyms in SECTION_SYNONYMS.items():
        sections[sec] = extract_section_lines_from_text(text_cleaned, synonyms, ignore_lines=ignore_lines)

    return text, contacts, sections

# ------------------ Q&A Function ------------------
def answer_question(q, contacts, sections):
    q_low = q.lower()

    # Name
    if "name" in q_low and "name" in contacts: return f"Name: {contacts['name']}"
    if "linkedin" in q_low and "linkedin" in contacts: return f"LinkedIn: {contacts['linkedin']}"
    if "github" in q_low and "github" in contacts: return f"GitHub: {contacts['github']}"
    if ("gmail" in q_low or "email" in q_low) and "gmail" in contacts: return f"Gmail: {contacts['gmail']}"
    if ("phone" in q_low or "mobile" in q_low) and "phonenumber" in contacts: return f"Phone: {contacts['phonenumber']}"

    # Sections
    for sec, synonyms in SECTION_SYNONYMS.items():
        if any(word in q_low for word in synonyms):
            if sections.get(sec):
                matched_word = [word for word in synonyms if word in q_low]
                heading = matched_word[0].title() if matched_word else sec.title()
                return f"{heading}:\n" + "\n".join(f"- {x}" for x in sections[sec])
            else:
                return f"No {sec} found in the resume."

    return "Sorry, I could not find the answer to that question."
