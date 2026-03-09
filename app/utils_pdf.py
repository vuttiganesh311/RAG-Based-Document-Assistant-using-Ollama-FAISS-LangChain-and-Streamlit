import fitz
import pdfplumber
import io

try:
    import pytesseract
    from PIL import Image
    # Test if tesseract is available
    pytesseract.get_tesseract_version()
    TESSERACT_AVAILABLE = True
except (ImportError, Exception):
    TESSERACT_AVAILABLE = False

def extract_text_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    text_blocks = []
    for page_num, page in enumerate(doc):
        blocks = page.get_text("blocks")
        for block in blocks:
            text_blocks.append({
                'page_content': block[4],
                'page': page_num + 1,
                'type': 'text'
            })
    doc.close()
    return text_blocks

def extract_tables_from_pdf(pdf_path):
    tables = []
    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages):
            page_tables = page.extract_tables()
            for table in page_tables:
                if table:
                    header = '| ' + ' | '.join(str(cell or '') for cell in table[0]) + ' |'
                    separator = '| ' + ' | '.join('---' for _ in table[0]) + ' |'
                    body = '\n'.join('| ' + ' | '.join(str(cell or '') for cell in row) + ' |' for row in table[1:])
                    md = f"{header}\n{separator}\n{body}"
                    tables.append({
                        'page_content': md,
                        'page': page_num + 1,
                        'type': 'table'
                    })
    return tables

def extract_images_from_pdf(pdf_path):
    images = []
    doc = fitz.open(pdf_path)
    for page_num, page in enumerate(doc):
        for img_index, img in enumerate(page.get_images(full=True)):
            xref = img[0]
            base_image = doc.extract_image(xref)
            image_bytes = base_image["image"]
            if TESSERACT_AVAILABLE:
                image = Image.open(io.BytesIO(image_bytes))
                text = pytesseract.image_to_string(image)
                images.append({
                    'page_content': f"[OCR from image on page {page_num + 1}]\n{text}",
                    'page': page_num + 1,
                    'type': 'ocr'
                })
    doc.close()
    return images

def process_pdf(pdf_path):
    text = extract_text_from_pdf(pdf_path)
    tables = extract_tables_from_pdf(pdf_path)
    images = extract_images_from_pdf(pdf_path)
    return text + tables + images