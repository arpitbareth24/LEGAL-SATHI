import io
import os

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".png", ".jpg", ".jpeg", ".webp"}


class ExtractionResult:
    def __init__(self, text, used_ocr=False, note=None):
        self.text = text
        self.used_ocr = used_ocr
        self.note = note


def get_extension(filename):
    return os.path.splitext(filename or "")[1].lower()


def _extract_txt(file_bytes):
    return ExtractionResult(file_bytes.decode("utf-8", errors="ignore"))


def _extract_docx(file_bytes):
    import docx
    doc = docx.Document(io.BytesIO(file_bytes))
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    # Also pull text out of any tables in the document.
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    paragraphs.append(cell.text)
    return ExtractionResult("\n".join(paragraphs))


def _ocr_image(pil_image):
    """Run OCR on a single image. Returns '' if Tesseract isn't installed,
    rather than raising, so callers can degrade gracefully."""
    try:
        import pytesseract
        return pytesseract.image_to_string(pil_image, lang="eng+hin")
    except Exception:
        try:
            import pytesseract
            return pytesseract.image_to_string(pil_image)
        except Exception:
            return ""


def _extract_image(file_bytes):
    from PIL import Image
    img = Image.open(io.BytesIO(file_bytes))
    text = _ocr_image(img)
    if not text.strip():
        return ExtractionResult(
            "",
            used_ocr=True,
            note="No text could be read from this image. Tesseract OCR may not be installed, "
                 "or the image may not contain readable text.",
        )
    return ExtractionResult(text, used_ocr=True)


def _extract_pdf(file_bytes):
    import fitz  # PyMuPDF

    pdf = fitz.open(stream=file_bytes, filetype="pdf")
    text_parts = [page.get_text() for page in pdf]
    combined = "\n".join(text_parts)

    # If there's barely any extractable text, this is probably a scanned
    # PDF with no text layer — fall back to rendering each page as an
    # image and running OCR on it.
    if len(combined.strip()) > 30:
        pdf.close()
        return ExtractionResult(combined)

    ocr_parts = []
    for page in pdf:
        pix = page.get_pixmap(dpi=200)
        img_bytes = pix.tobytes("png")
        from PIL import Image
        img = Image.open(io.BytesIO(img_bytes))
        ocr_parts.append(_ocr_image(img))
    pdf.close()

    ocr_text = "\n".join(ocr_parts).strip()
    if not ocr_text:
        return ExtractionResult(
            "",
            used_ocr=True,
            note="This PDF has no selectable text and OCR couldn't extract anything. "
                 "Tesseract OCR may not be installed, or the scan quality may be too low.",
        )
    return ExtractionResult(ocr_text, used_ocr=True)


def extract_text(file_bytes, filename):
    """Extract plain text from an uploaded document, regardless of whether
    it has a text layer (native PDF/DOCX/TXT) or is a scanned/image-only
    document (falls back to OCR). Returns an ExtractionResult."""
    ext = get_extension(filename)

    if ext == ".txt":
        return _extract_txt(file_bytes)
    if ext == ".docx":
        return _extract_docx(file_bytes)
    if ext == ".pdf":
        return _extract_pdf(file_bytes)
    if ext in (".png", ".jpg", ".jpeg", ".webp"):
        return _extract_image(file_bytes)

    return ExtractionResult(
        "",
        note=f"Unsupported file type '{ext}'. Supported types: {', '.join(sorted(SUPPORTED_EXTENSIONS))}.",
    )
