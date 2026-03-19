# Intelligent Document Understanding System for CA Firms

A comprehensive document processing system designed for Chartered Accountant firms to automatically classify, extract, validate, and segregate financial documents.

## Features

- **Multi-Document Support**: Handles Invoices, Bills, Receipts, PAN Cards, and GST Documents
- **Robust OCR**: Advanced text extraction with image preprocessing
- **Smart Classification**: Rule-based and keyword-driven document classification
- **Information Extraction**: Extracts key fields specific to each document type
- **Validation**: Validates extracted data against business rules
- **Automatic Segregation**: Organizes documents into type-specific folders
- **Structured Output**: Generates CSV files for easy data analysis
- **Error Handling**: Comprehensive logging and error recovery
- **Explainability**: Provides confidence scores and reasoning for classifications

## Installation

### Prerequisites

1. **Python 3.8+**
2. **Tesseract OCR**: Download and install from [https://github.com/tesseract-ocr/tesseract](https://github.com/tesseract-ocr/tesseract)
   - Windows: Install to `C:\Program Files\Tesseract-OCR\`
   - Update the path in `config.py` if installed elsewhere

### Setup

```bash
# Install required packages
pip install -r requirements.txt
```

## Directory Structure

```
IPCV/
├── input_documents/          # Place your documents here
├── output/                   # Processed results
│   ├── invoices/
│   ├── bills/
│   ├── receipts/
│   ├── pan_cards/
│   ├── gst_documents/
│   └── unknown/
├── logs/                     # System logs
├── config.py                 # Configuration settings
├── classifier.py             # Document classification
├── ocr_extractor.py         # OCR and text extraction
├── extractors/              # Document-specific extractors
│   ├── invoice_extractor.py
│   ├── bill_extractor.py
│   ├── receipt_extractor.py
│   ├── pan_extractor.py
│   └── gst_extractor.py
├── validator.py             # Data validation
├── csv_generator.py         # CSV output generation
└── main.py                  # Main orchestration script
```

## Usage

### Option 1: Web Interface (Recommended)

1. **Start the web server**:
   ```bash
   python run_web.py
   ```
   The browser will automatically open to `http://localhost:5000`

2. **Using the Web Interface**:
   - **Upload Tab**: Drag & drop files or use file picker
   - **Processing Tab**: Start processing with one click
   - **Results Tab**: View results, charts, and download reports
   - **Settings Tab**: Configure thresholds and manage data

3. **Features**:
   - Real-time progress tracking
   - Visual document type distribution
   - Download results as CSV, Excel, or JSON
   - File management interface
   - System statistics dashboard

### Option 2: Command Line

1. **Place documents** in the `input_documents/` folder
2. **Run the system**:
   ```bash
   python main.py
   ```
3. **Check results**:
   - Segregated documents in `output/` subfolders
   - CSV files with extracted data in `output/`
   - Logs in `logs/` folder

### Web Server Guide

For complete web server documentation, see [WEB_SERVER_GUIDE.md](WEB_SERVER_GUIDE.md)

## Configuration

Edit `config.py` to customize:
- Input/output directories
- OCR settings
- Classification keywords
- Validation rules
- CSV output columns
- Confidence thresholds

## Output

For each document type, the system generates:
- **Segregated folder**: Original document copied to type-specific folder
- **CSV file**: Structured data with all extracted fields
- **Log file**: Processing details and any errors

## Accuracy & Robustness

- **Image Preprocessing**: Denoise, threshold, deskew for better OCR
- **Multiple OCR Engines**: Falls back to alternative methods if primary fails
- **Confidence Scores**: Each extraction includes confidence metrics
- **Validation**: Business rule validation for critical fields
- **Error Recovery**: Continues processing even if individual documents fail

## Explainability

- Detailed logs showing classification reasoning
- Confidence scores for each extracted field
- Validation status and error messages in CSV output
- Preview of extracted text for unknown documents

## Support

For issues or enhancements, check the logs in the `logs/` directory for detailed error information.
