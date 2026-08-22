import fitz  # PyMuPDF
import logging
from typing import Union, BinaryIO

logger = logging.getLogger(__name__)

# Check for OCR engine availability dynamically
ocr_engine_name = None
ocr_instance = None

try:
    from rapidocr_onnxruntime import RapidOCR
    ocr_instance = RapidOCR()
    ocr_engine_name = "rapidocr"
    logger.info("OCR Fallback active using RapidOCR.")
except Exception:
    try:
        import pytesseract
        ocr_engine_name = "pytesseract"
        logger.info("OCR Fallback active using PyTesseract.")
    except Exception:
        try:
            import easyocr
            # Load English reader
            ocr_instance = easyocr.Reader(['en'], gpu=False)
            ocr_engine_name = "easyocr"
            logger.info("OCR Fallback active using EasyOCR.")
        except Exception:
            logger.info("No local OCR engine found. Scanned resumes will be skipped.")

def extract_text_from_pdf(pdf_source: Union[str, BinaryIO, bytes]) -> str:
    """
    Extracts all text from a PDF. If standard text extraction yields no result,
    it automatically falls back to rendering page images and running OCR.
    """
    doc = None
    text = ""
    try:
        if isinstance(pdf_source, str):
            doc = fitz.open(pdf_source)
        elif isinstance(pdf_source, bytes):
            doc = fitz.open(stream=pdf_source, filetype="pdf")
        else:
            pdf_bytes = pdf_source.read()
            if hasattr(pdf_source, "seek"):
                pdf_source.seek(0)
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            page_text = page.get_text()
            
            # OCR Fallback if page has no extractable text layer
            if not page_text.strip() and ocr_engine_name:
                try:
                    # Convert PDF page to high-quality image bytes
                    pix = page.get_pixmap(dpi=150)
                    img_bytes = pix.tobytes("png")
                    
                    if ocr_engine_name == "rapidocr" and ocr_instance:
                        result, _ = ocr_instance(img_bytes)
                        if result:
                            # RapidOCR returns list of lines: [[box, text, confidence], ...]
                            page_text = "\n".join([line[1] for line in result])
                            
                    elif ocr_engine_name == "pytesseract":
                        from PIL import Image
                        import io
                        image = Image.open(io.BytesIO(img_bytes))
                        page_text = pytesseract.image_to_string(image)
                        
                    elif ocr_engine_name == "easyocr" and ocr_instance:
                        result = ocr_instance.readtext(img_bytes, detail=0)
                        if result:
                            page_text = "\n".join(result)
                            
                except Exception as ocr_err:
                    logger.error(f"OCR processing failed on page {page_num}: {str(ocr_err)}")
            
            if page_text:
                text += page_text + "\n"
                
    except Exception as e:
        logger.error(f"Error extracting text from PDF: {str(e)}")
        raise ValueError(f"Failed to read PDF: {str(e)}")
    finally:
        if doc:
            doc.close()
            
    # Clean whitespace
    cleaned_text = []
    for line in text.splitlines():
        line_stripped = line.strip()
        if line_stripped:
            cleaned_text.append(line_stripped)
            
    return "\n".join(cleaned_text)
