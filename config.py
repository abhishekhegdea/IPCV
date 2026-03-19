"""
Configuration file for Document Understanding System
"""
import os
from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).parent
INPUT_DIR = BASE_DIR / "input_documents"
OUTPUT_DIR = BASE_DIR / "output"
LOGS_DIR = BASE_DIR / "logs"

# Create directories if they don't exist
INPUT_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# Subdirectories for segregated documents
SEGREGATED_DIRS = {
    "Invoice": OUTPUT_DIR / "invoices",
    "Bill": OUTPUT_DIR / "bills",
    "Receipt": OUTPUT_DIR / "receipts",
    "PAN Card": OUTPUT_DIR / "pan_cards",
    "GST Document": OUTPUT_DIR / "gst_documents",
    "Unknown": OUTPUT_DIR / "unknown"
}

# Create segregated directories
for dir_path in SEGREGATED_DIRS.values():
    dir_path.mkdir(exist_ok=True)

# OCR Configuration
def _resolve_tesseract_path() -> str:
    """Resolve Tesseract executable path from env, PATH, or common locations."""
    env_path = os.environ.get("TESSERACT_CMD")
    if env_path and Path(env_path).exists():
        return env_path

    from shutil import which

    which_path = which("tesseract")
    if which_path:
        return which_path

    common_paths = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        r"C:\Tesseract-OCR\tesseract.exe",
    ]
    for path in common_paths:
        if Path(path).exists():
            return path

    return common_paths[0]

TESSERACT_PATH = _resolve_tesseract_path()
OCR_LANG = "eng"
OCR_CONFIG = r'--oem 3 --psm 6'  # LSTM OCR Engine, Assume uniform block of text

# Image preprocessing parameters
IMAGE_PREPROCESSING = {
    "resize_factor": 2.0,
    "denoise": True,
    "threshold": True,
    "deskew": True
}

# Document type keywords for classification
DOCUMENT_KEYWORDS = {
    "Invoice": [
        "invoice", "invoice no", "invoice number", "invoice date",
        "tax invoice", "commercial invoice", "proforma invoice",
        "bill to", "ship to", "invoice #"
    ],
    "Bill": [
        "bill", "billing", "amount due", "bill number", "bill date",
        "utility bill", "electricity bill", "water bill", "phone bill"
    ],
    "Receipt": [
        "receipt", "payment receipt", "receipt no", "received from",
        "receipt number", "transaction receipt", "cash receipt",
        "received with thanks"
    ],
    "PAN Card": [
        "income tax department", "permanent account number", "pan",
        "govt. of india", "signature", "father", "date of birth"
    ],
    "GST Document": [
        "gstin", "gst", "goods and services tax", "igst", "cgst", "sgst",
        "tax invoice", "hsn", "sac code", "gstin no", "place of supply"
    ]
}

# Validation rules
VALIDATION_RULES = {
    "PAN": {
        "pattern": r"[A-Z]{5}[0-9]{4}[A-Z]{1}",
        "length": 10
    },
    "GSTIN": {
        "pattern": r"[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}",
        "length": 15
    },
    "date_formats": [
        "%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d",
        "%d.%m.%Y", "%d %b %Y", "%d %B %Y",
        "%b %d, %Y", "%B %d, %Y"
    ],
    "amount_pattern": r"(?:Rs\.?\s*|INR\s*|₹\s*)?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)"
}

# CSV output columns for each document type
CSV_COLUMNS = {
    "Invoice": [
        "file_name", "document_type", "invoice_number", "invoice_date",
        "vendor_name", "customer_name", "total_amount", "tax_amount",
        "net_amount", "currency", "due_date", "extraction_confidence",
        "validation_status", "errors"
    ],
    "Bill": [
        "file_name", "document_type", "bill_number", "bill_date",
        "biller_name", "customer_name", "total_amount", "due_date",
        "bill_type", "extraction_confidence", "validation_status", "errors"
    ],
    "Receipt": [
        "file_name", "document_type", "receipt_number", "receipt_date",
        "received_from", "amount", "payment_mode", "purpose",
        "extraction_confidence", "validation_status", "errors"
    ],
    "PAN Card": [
        "file_name", "document_type", "pan_number", "name", "father_name",
        "date_of_birth", "extraction_confidence", "validation_status", "errors"
    ],
    "GST Document": [
        "file_name", "document_type", "gstin", "invoice_number", "invoice_date",
        "vendor_name", "customer_gstin", "taxable_amount", "cgst", "sgst",
        "igst", "total_amount", "extraction_confidence", "validation_status", "errors"
    ],
    "Unknown": [
        "file_name", "document_type", "extracted_text_preview",
        "classification_confidence", "reason"
    ]
}

# Confidence thresholds
CLASSIFICATION_CONFIDENCE_THRESHOLD = 0.6
EXTRACTION_CONFIDENCE_THRESHOLD = 0.5

# Logging configuration
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_LEVEL = "INFO"
