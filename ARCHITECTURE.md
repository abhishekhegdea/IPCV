# System Architecture and Design

## Overview

The Intelligent Document Understanding System is built with a modular, pipeline-based architecture designed for extensibility, robustness, and accuracy.

```
┌─────────────────────────────────────────────────────────────┐
│                    INPUT DOCUMENTS                          │
│          (Invoices, Bills, Receipts, PAN, GST)             │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                 OCR & PREPROCESSING                          │
│  • Image Enhancement (Denoise, Deskew, Threshold)           │
│  • Text Extraction (Tesseract OCR)                          │
│  • Layout Detection                                          │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              DOCUMENT CLASSIFICATION                         │
│  • Keyword Matching                                          │
│  • Pattern Recognition                                       │
│  • Confidence Scoring                                        │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│            INFORMATION EXTRACTION                            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Invoice    │ Bill    │ Receipt │ PAN  │ GST       │   │
│  │  Extractor  │ Extract │ Extract │ Extr │ Extractor │   │
│  └──────────────────────────────────────────────────────┘   │
│  • Field Identification                                      │
│  • Pattern Matching (Regex)                                 │
│  • Contextual Extraction                                     │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                DATA VALIDATION                               │
│  • Format Validation (PAN, GSTIN, Dates)                    │
│  • Business Rules (Amount calculations)                     │
│  • Required Fields Check                                     │
│  • Cross-Document Validation                                │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│            DOCUMENT SEGREGATION                              │
│  • Copy to Type-Specific Folders                            │
│  • Maintain Original Files                                   │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│               OUTPUT GENERATION                              │
│  • CSV Files (per document type)                            │
│  • Summary CSV (all documents)                              │
│  • Excel Report (multi-sheet)                               │
│  • JSON Results                                              │
│  • Processing Logs                                           │
└─────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. OCR Extractor (`ocr_extractor.py`)

**Purpose**: Convert images to machine-readable text

**Key Features**:
- **Image Preprocessing**: Enhances image quality for better OCR
  - Denoising: Removes noise and artifacts
  - Deskewing: Corrects tilted images
  - Thresholding: Converts to binary for better text recognition
  - Resizing: Scales images for optimal OCR performance
  
- **OCR Engine**: Tesseract with configurable parameters
  - Multiple language support
  - Layout detection
  - Confidence scoring per word/line

- **Fallback Mechanisms**: Can integrate alternative OCR engines

**Technology**: 
- OpenCV for image processing
- Tesseract for OCR
- PIL for image handling

---

### 2. Document Classifier (`classifier.py`)

**Purpose**: Identify document type from extracted text

**Classification Strategy**:
1. **Keyword Matching**: Searches for document-specific keywords
2. **Weighted Scoring**: Important keywords get higher weights
3. **Confidence Calculation**: Normalizes scores to 0-1 range
4. **Validation Rules**: Additional checks for accuracy

**Document Types**:
- Invoice: Commercial documents with line items and totals
- Bill: Utility bills with account numbers and due dates
- Receipt: Payment confirmation documents
- PAN Card: Government-issued tax identification
- GST Document: Tax invoices with GSTIN

**Confidence Threshold**: Configurable (default 0.6)

**Explainability**: Provides matched keywords and score breakdown

---

### 3. Information Extractors (`extractors/`)

**Base Extractor** (`base_extractor.py`):
- Common extraction methods (dates, amounts, emails, phone numbers)
- PAN/GSTIN pattern matching
- Field-value pair extraction
- Confidence calculation

**Specialized Extractors**:

#### Invoice Extractor
Extracts:
- Invoice number, date
- Vendor and customer details
- Line items
- Amounts (net, tax, total)
- Currency, due date

#### Bill Extractor
Extracts:
- Bill number, date
- Biller and customer details
- Bill type (electricity, water, phone, etc.)
- Total amount, due date
- Billing period

#### Receipt Extractor
Extracts:
- Receipt number, date
- Payer information
- Amount, payment mode
- Purpose/description
- Transaction ID

#### PAN Extractor
Extracts:
- PAN number (format: AAAAA9999A)
- Cardholder name
- Father's name
- Date of birth

#### GST Extractor
Extracts:
- GSTIN (vendor and customer)
- Invoice details
- Place of supply
- Taxable amount
- CGST, SGST, IGST
- Total amount
- HSN/SAC codes

**Extraction Techniques**:
- Regular expressions for patterns
- Contextual label search
- Proximity-based extraction
- Table detection (for line items)

---

### 4. Data Validator (`validator.py`)

**Purpose**: Ensure data quality and correctness

**Validation Types**:

1. **Format Validation**:
   - PAN: `[A-Z]{5}[0-9]{4}[A-Z]{1}`
   - GSTIN: `[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}`
   - Dates: Multiple format support
   - Amounts: Numeric validation

2. **Business Rules**:
   - Invoice: Net + Tax = Total
   - GST: Cannot have CGST/SGST and IGST together
   - GST: Taxable + CGST + SGST + IGST = Total
   - Amounts: Non-negative values

3. **Required Fields**:
   - Document-specific mandatory fields
   - Cross-field dependencies

4. **Cross-Document Validation**:
   - Duplicate detection
   - Consistency checks

**Output**: Boolean valid flag + list of specific errors

---

### 5. CSV Generator (`csv_generator.py`)

**Purpose**: Create structured output files

**Features**:
- **Type-Specific CSVs**: Each document type gets its own CSV
- **Summary CSV**: Combined view of all documents
- **Excel Reports**: Multi-sheet workbook with summary
- **Incremental Processing**: Append to master CSV files
- **Timestamp Naming**: Prevents file overwrites

**CSV Columns**: Configurable per document type in `config.py`

**Data Formatting**:
- Lists → Comma-separated strings
- Floats → Rounded to 2 decimals
- Dictionaries → JSON strings

**Technology**: Pandas for DataFrame operations

---

### 6. Main Orchestrator (`main.py`)

**Purpose**: Coordinate entire processing pipeline

**Workflow**:
```python
for each document:
    1. Extract text (OCR)
    2. Classify document type
    3. Extract information
    4. Validate extracted data
    5. Segregate to type folder
    6. Collect results

After batch:
    7. Generate CSVs
    8. Create Excel report
    9. Cross-validate
    10. Print summary
```

**Features**:
- Progress tracking (tqdm)
- Error recovery (continues on failures)
- Comprehensive logging
- Results compilation

---

## Data Flow

```
Image File
    ↓
[OCR] → Raw Text + Confidence
    ↓
[Classifier] → Document Type + Confidence + Details
    ↓
[Extractor] → Structured Data + Confidence
    ↓
[Validator] → Valid/Invalid + Errors
    ↓
[Segregator] → Copied to Type Folder
    ↓
[CSV Generator] → CSV/Excel Files
```

## Error Handling

**Multi-Level Error Handling**:

1. **Component Level**: Try-catch in each module
2. **Document Level**: Failed documents don't stop batch
3. **Logging**: All errors logged with context
4. **Graceful Degradation**: Partial data still saved

**Error Types**:
- OCR failures → Logged, marked as failed
- Classification failures → Marked as "Unknown"
- Extraction failures → Empty fields with errors noted
- Validation failures → Data saved with validation errors

## Logging Strategy

**Log Levels**:
- DEBUG: Detailed processing steps
- INFO: Major milestones, success messages
- WARNING: Non-critical issues, low confidence
- ERROR: Processing failures, exceptions

**Log Locations**:
- Console: Real-time feedback
- File: `logs/processing_YYYYMMDD_HHMMSS.log`

**Log Contents**:
- Timestamp
- Component name
- Log level
- Message
- Exception traceback (if applicable)

## Configuration Management

**Central Configuration** (`config.py`):
- Paths (input, output, logs)
- OCR settings
- Classification keywords
- Validation rules
- CSV columns
- Thresholds

**Benefits**:
- Single source of truth
- Easy customization
- No code changes needed for adjustments

## Extensibility Points

### Adding New Document Types:

1. **config.py**: Add keywords and CSV columns
2. **extractors/**: Create new extractor class
3. **validator.py**: Add validation method
4. **main.py**: Register extractor

### Enhancing OCR:

1. Subclass `OCRExtractor`
2. Override `_perform_ocr` method
3. Add alternative engine logic

### Custom Validation:

1. Add rules to `VALIDATION_RULES` in config
2. Implement validation method in `validator.py`

### Alternative Storage:

1. Create storage adapter
2. Implement interface methods
3. Swap in `main.py`

## Performance Considerations

**Bottlenecks**:
1. OCR (most time-consuming)
2. Image preprocessing
3. File I/O

**Optimizations**:
- Image resizing before OCR
- Parallel processing for batches
- Caching preprocessed images
- Batch database writes

**Scalability**:
- Stateless design (can parallelize)
- No shared state between documents
- Database-ready architecture

## Security & Privacy

**Considerations**:
- No cloud transmission by default
- Local processing only
- Configurable data retention
- Sanitization of sensitive data

**Best Practices**:
- Don't commit actual documents
- Use .gitignore for sensitive data
- Secure API endpoints if exposed
- Encrypt at rest for production

## Testing Strategy

**Unit Tests**: Individual component testing
- OCR extraction accuracy
- Classification precision
- Extraction field coverage
- Validation rule correctness

**Integration Tests**: End-to-end pipeline
- Full document processing
- Multi-document batches
- Error scenarios

**Test Utilities**:
- `test_utils.py`: Component testing
- Sample documents for validation

## Future Enhancements

**Potential Additions**:
1. Machine learning classification
2. Table extraction (complex layouts)
3. Multi-page document support
4. Handwriting recognition
5. Real-time processing API
6. Web interface
7. Mobile app integration
8. Cloud deployment options
9. Advanced analytics dashboard
10. Automatic learning from corrections

## Dependencies

**Core**:
- Python 3.8+
- Tesseract OCR

**Python Libraries**:
- pytesseract: OCR interface
- opencv-python: Image processing
- Pillow: Image handling
- pandas: Data manipulation
- numpy: Numerical operations
- tqdm: Progress bars

**Optional**:
- EasyOCR: Alternative OCR
- scikit-learn: ML classification
- openpyxl: Excel generation

## System Requirements

**Minimum**:
- CPU: Dual-core 2.0 GHz
- RAM: 4 GB
- Disk: 1 GB free space
- OS: Windows 10, Linux, macOS

**Recommended**:
- CPU: Quad-core 2.5 GHz+
- RAM: 8 GB+
- Disk: 5 GB+ SSD
- OS: Windows 10/11, Ubuntu 20.04+, macOS 11+

**For Large Scale**:
- Multi-core CPU
- 16 GB+ RAM
- GPU for EasyOCR
- Database server

---

## Conclusion

This architecture provides:
- ✅ **Modularity**: Easy to modify and extend
- ✅ **Robustness**: Handles errors gracefully
- ✅ **Accuracy**: Multiple validation layers
- ✅ **Explainability**: Detailed logging and confidence scores
- ✅ **Scalability**: Can handle large volumes
- ✅ **Maintainability**: Clean, documented code

The system is production-ready for CA firms processing financial documents at scale.
