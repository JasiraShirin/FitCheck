"""Read the text out of an uploaded PDF resume with pypdf."""
from pypdf import PdfReader

MAX_PDF_BYTES = 5 * 1024 * 1024  # 5 MB
MIN_TEXT_CHARS = 50  # less than this usually means a scanned image, not real text


class PDFError(Exception):
    """A problem with the PDF, with a message that is safe to show the user."""


def extract_text(uploaded_file) -> str:
    """Return the text of an uploaded PDF, or raise PDFError with a friendly message."""
    if not uploaded_file.name.lower().endswith(".pdf"):
        raise PDFError("Please upload a PDF file (.pdf).")
    if uploaded_file.size > MAX_PDF_BYTES:
        raise PDFError("This PDF is too large. Please upload a file under 5 MB.")

    try:
        reader = PdfReader(uploaded_file)
        if reader.is_encrypted and not reader.decrypt(""):
            raise PDFError("This PDF is password-protected. Please remove the password and upload it again.")
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    except PDFError:
        raise
    except Exception:
        raise PDFError("We couldn't read this PDF. It may be damaged. Please try another file.")

    text = text.strip()
    if len(text) < MIN_TEXT_CHARS:
        raise PDFError(
            "We couldn't find text in this PDF. It may be a scanned image or photo. "
            "Please save your resume as a PDF from Word or Google Docs, or type your details instead."
        )
    return text
