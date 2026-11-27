import re
from pypdf import PdfReader


class ResumeError(Exception):
    pass


def extract_text_from_pdf(file_stream):
    text = ""
    try:
        reader = PdfReader(file_stream)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + " "
    except Exception as e:
        raise ResumeError(f"Could not read PDF: {e}")
    return text


def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^a-z\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def parse_resume(file_stream):
    raw_text = extract_text_from_pdf(file_stream)
    if not raw_text.strip():
        raise ResumeError("Could not extract text from the PDF. The file may be scanned or empty.")
    return clean_text(raw_text)
