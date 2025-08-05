import cv2
import json
import os
import re
import pdfplumber
import datetime
from typing import Dict, Tuple
from collections import defaultdict
import pytesseract
from PIL import Image
import numpy as np

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def preprocess_image_for_ocr(pil_img: Image.Image) -> Image.Image:
    # Convert to grayscale, enhance contrast
    img = np.array(pil_img.convert("L"))
    _, thresh = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return Image.fromarray(thresh)


def extract_text_ocr_fallback(pdf_path: str) -> str:
    """
    Extracts text from a PDF using the text layer if available.
    Falls back to OCR for pages with no or poor text content.
    Also handles rotated, noisy, or multi-column pages.
    """
    text = ""

    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            try:
                page_text = page.extract_text()

                if page_text and len(page_text.strip()) > 50:
                    # Text layer is meaningful
                    text += page_text + "\n"
                else:
                    # Fallback to OCR
                    img = page.to_image(resolution=300).original
                    preprocessed = preprocess_image_for_ocr(img)

                    # Optional: detect and correct rotation
                    try:
                        osd = pytesseract.image_to_osd(preprocessed)
                        if "Rotate: 90" in osd:
                            preprocessed = preprocessed.rotate(-90, expand=True)
                        elif "Rotate: 270" in osd:
                            preprocessed = preprocessed.rotate(-270, expand=True)
                    except:
                        pass  # fail silently

                    ocr_text = pytesseract.image_to_string(preprocessed)
                    text += ocr_text + "\n"

            except Exception as e:
                text += f"\n[Error reading page {i}: {str(e)}]\n"

    return text.strip()

def extract_contact_info(text: str) -> Dict[str, str]:
    """
    Attempts to extract contact info (email, phone, LinkedIn, etc.) from text.
    """
    contact = {}

    # Email
    email_match = re.search(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", text)
    if email_match:
        contact["email"] = email_match.group()

    # Phone number
    phone_match = re.search(r"(\+?\d[\d\-\(\) ]{7,}\d)", text)
    if phone_match:
        contact["phone"] = phone_match.group()

    # LinkedIn
    linkedin_match = re.search(r"(https?://)?(www\.)?linkedin\.com/in/[^\s,;]+", text)
    if linkedin_match:
        contact["linkedin"] = linkedin_match.group()

    # GitHub
    github_match = re.search(r"(https?://)?(www\.)?github\.com/[^\s,;]+", text)
    if github_match:
        contact["github"] = github_match.group()

    # Portfolio / Website
    site_match = re.search(r"https?://[^\s]+", text)
    if site_match:
        contact["portfolio"] = site_match.group()

    return contact


def extract_name(text: str) -> str:
    """
    Naively extract name from the top of resume (before contact info).
    """
    lines = text.strip().split("\n")
    for line in lines:
        if 2 <= len(line.split()) <= 4 and not re.search(r'\d', line):  # e.g., "John Doe"
            return line.strip()
    return ""


def normalize_section_name(header: str) -> str:
    """
    Normalizes various header names to a consistent format.
    """
    mapping = {
        "professional summary": "summary",
        "objective": "summary",
        "work experience": "experience",
        "professional experience": "experience",
        "technical skills": "skills",
        "achievements": "awards",
        "personal information": "contact",
    }
    cleaned = re.sub(r"[^a-zA-Z ]", "", header).strip().lower()
    return mapping.get(cleaned, cleaned)


def split_resume_into_sections(full_text: str) -> Tuple[Dict[str, str], Dict[str, str]]:
    """
    Splits resume text into sections and extracts contact info and name.
    Unknown/missing sections are labeled as 'misc_X'.
    """
    full_text = clean_ocr_text(full_text)
    sections: Dict[str, str] = {}
    used_names = defaultdict(int)

    # Define section headers
    section_headers = [
        "objective", "summary", "professional summary", "education", "work experience",
        "experience", "professional experience", "skills", "technical skills",
        "projects", "certifications", "achievements", "awards", "interests",
        "languages", "publications", "contact", "personal information"
    ]

    header_pattern = re.compile(
        r"(?i)^(" + "|".join(re.escape(h) for h in section_headers) + r")\b.*", re.MULTILINE
    )

    matches = list(header_pattern.finditer(full_text))
    matches.append(None) #type:ignore # Sentinel for last section

    # Top of resume → extract name/contact info
    top_text = full_text[:matches[0].start()] if matches else full_text[:1000]
    contact_info = extract_contact_info(top_text)
    contact_info["name"] = extract_name(top_text)

    # Section splitting
    for i in range(len(matches) - 1):
        start = matches[i].start()
        end = matches[i + 1].start() if matches[i + 1] else len(full_text)

        raw_header = matches[i].group().strip()
        section_name = normalize_section_name(raw_header)
        section_text = full_text[start:end].strip()

        # Ensure unique keys like "skills", "skills_1" if repeated
        if section_name in sections:
            used_names[section_name] += 1
            section_name = f"{section_name}_{used_names[section_name]}"
        else:
            used_names[section_name] = 0

        sections[section_name] = section_text

    # Handle remaining text as 'misc'
    last_section_end = matches[-2].end() if len(matches) > 1 else 0
    leftover = full_text[last_section_end:].strip()
    if leftover:
        misc_key = f"misc_{len(sections)}"
        sections[misc_key] = leftover

    return sections, contact_info


def process_resume(pdf_path: str):
    """
    Processes a resume PDF and returns structured JSON with sections.
    """
    full_text = extract_text_ocr_fallback(pdf_path)
    sections = split_resume_into_sections(full_text)
    return sections

def clean_ocr_text(text: str) -> str:
    text = re.sub(r'[^\x00-\x7F]+', ' ', text)  # remove non-ascii
    text = re.sub(r'\n{2,}', '\n', text)        # collapse multiple line breaks
    text = re.sub(r'[ \t]{2,}', ' ', text)      # collapse extra spaces
    return text.strip()

# -----------------------------
# CLI Test Run
# -----------------------------
if __name__ == "__main__":
    resume_path = "test_files/utsav.pdf"
    timestamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    output_filename = f"output-{timestamp}.json"

    try:
        sections = process_resume(resume_path)
        with open(output_filename, "w", encoding="utf-8") as f:
            json.dump(sections, f, ensure_ascii=False, indent=2)
        print(f"Output written to {output_filename}")
    except Exception as e:
        print(f"Error: {e}")
