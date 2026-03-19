# Quick Start Guide

Get started with the Document Understanding System in 5 minutes!

## 1. Prerequisites Check

✅ Python 3.8+ installed
✅ Tesseract OCR installed

Verify:
```bash
python --version
tesseract --version
```

## 2. Install Dependencies

```bash
pip install -r requirements.txt
```

## 3. Add Documents

Place your financial documents in the `input_documents/` folder:
- Invoices
- Bills  
- Receipts
- PAN Cards
- GST Documents

Supported formats: JPG, PNG, PDF, TIFF, BMP

## 4. Run the System

```bash
python main.py
```

The system will:
1. ✓ Extract text from each document
2. ✓ Classify document types
3. ✓ Extract key information
4. ✓ Validate extracted data
5. ✓ Segregate documents by type
6. ✓ Generate CSV and Excel reports

## 5. Check Results

Find your results in the `output/` directory:

```
output/
├── invoices/           # Segregated invoice files
├── bills/              # Segregated bill files
├── receipts/           # Segregated receipt files
├── pan_cards/          # Segregated PAN cards
├── gst_documents/      # Segregated GST documents
├── invoice_*.csv       # Invoice data
├── bill_*.csv          # Bill data
├── receipt_*.csv       # Receipt data
├── summary_*.csv       # All documents summary
└── document_report_*.xlsx  # Excel report
```

## Example Output

The CSV files contain structured data like:

**Invoices:**
- Invoice Number, Date, Vendor, Customer, Amount, Tax, etc.

**Bills:**
- Bill Number, Date, Biller, Customer, Amount, Due Date, etc.

**Receipts:**
- Receipt Number, Date, Payer, Amount, Payment Mode, etc.

**PAN Cards:**
- PAN Number, Name, Father's Name, Date of Birth

**GST Documents:**
- GSTIN, Invoice Number, Date, Amounts, CGST, SGST, IGST, etc.

## Testing Individual Components

Test with a single document:

```bash
python test_utils.py input_documents/sample_invoice.jpg
```

Test specific components:

```bash
python test_utils.py sample.jpg --component ocr
python test_utils.py sample.jpg --component classify
python test_utils.py sample.jpg --component extract
```

## Common Use Cases

### Process Multiple Document Types
Just place all documents in `input_documents/` and run. The system automatically classifies and processes each type.

### Monthly Statement Processing
1. Create a new folder with the month name
2. Place all documents there
3. Update `INPUT_DIR` in config.py or use batch processing
4. Run the system
5. Archive the output folder

### Duplicate Detection
The system automatically detects duplicate invoice/bill numbers and reports them in the cross-validation results.

## Configuration

Edit `config.py` to customize:

- OCR settings (language, preprocessing)
- Classification keywords
- Validation rules
- CSV output columns
- Confidence thresholds

## Troubleshooting

**No text extracted?**
- Check image quality
- Verify Tesseract installation
- Try with a clearer image first

**Wrong classification?**
- Check classification confidence in logs
- Document might be "Unknown" if confidence is low
- Add keywords to `DOCUMENT_KEYWORDS` in config.py

**Validation errors?**
- Check the errors in CSV output
- Adjust validation rules in config.py if needed
- Some fields may be optional

**Performance slow?**
- Disable image preprocessing for faster processing
- Reduce image size before processing
- Process in smaller batches

## Next Steps

1. Review the generated CSVs and Excel reports
2. Check the logs for detailed processing information
3. Adjust configuration based on your document types
4. Integrate with your existing workflows

## Support

- Check `README.md` for detailed documentation
- Review `INSTALL.md` for installation help
- Examine logs in `logs/` directory for errors
- Test with `test_utils.py` to isolate issues

---

**Happy Processing!** 🚀
