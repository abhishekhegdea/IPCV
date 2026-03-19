# Web Server Setup & Usage Guide

## Quick Start

### Windows Users
```bash
python run_web.py
```

### Mac/Linux Users
```bash
python3 run_web.py
```

The script will:
1. ✓ Verify all dependencies are installed
2. ✓ Create necessary directories (input, output, logs)
3. ✓ Start the Flask development server
4. ✓ Automatically open your browser to http://localhost:5000

---

## Features

### 📊 Dashboard Tab
- **Statistics Grid**: View total files, processed documents, success rate
- **Quick Actions**: Start processing, upload files, download reports
- **Processing Progress**: Real-time progress bar during document processing

### 📁 Upload Tab
- **Drag & Drop**: Drag files directly onto the upload area
- **File Picker**: Click to browse and select files
- **File Management**: View uploaded files with size and date
- **Delete Files**: Remove individual documents before processing
- **Clear Folder**: Delete all files at once

### ⚙️ Processing Tab
- **Control Panel**: Start/Stop processing button
- **Progress Bar**: Visual progress with percentage
- **Pipeline Visualization**: 5-stage pipeline with status
- **Current File**: Shows which document is being processed
- **Error Messages**: Displays any processing errors

### 📈 Results Tab
- **Summary Cards**: Total, successful, failed count and success rate
- **Document Type Distribution**: Shows breakdown by document type
- **Charts**: Visual representation of document types (pie/doughnut)
- **Download Options**: 
  - CSV Summary
  - Excel Report
  - JSON Report

### ⚙️ Settings Tab
- **Confidence Threshold**: Adjust classification confidence (0-100%)
- **Data Management**: 
  - Clear Input Folder
  - Clear Output Folder
- **System Information**: View configuration details

---

## API Endpoints

### File Management
- **POST** `/api/upload` - Upload files
- **GET** `/api/files` - List uploaded files
- **DELETE** `/api/delete-file/<filename>` - Delete specific file
- **POST** `/api/clear-input` - Clear input folder

### Processing
- **POST** `/api/process` - Start document processing
- **GET** `/api/status` - Get processing status and progress
- **GET** `/api/results` - Get processing results

### Reports
- **GET** `/api/download/<report_type>` - Download reports
  - report_type: `csv`, `excel`, `json`

### Statistics
- **GET** `/api/stats` - Get system statistics

---

## Supported Document Types

### 1. Invoices
Extracts: invoice number, date, vendor, customer, amounts, tax, items

### 2. Bills
Extracts: bill number, date, biller, customer, total, due date

### 3. Receipts
Extracts: receipt number, date, received from, amount, payment mode

### 4. PAN Cards
Extracts: PAN number, name, father's name, DOB

### 5. GST Documents
Extracts: GSTIN, invoice details, taxable amount, tax breakdown

---

## Configuration

### Change Ports
Edit `app.py` and modify the Flask run configuration:

```python
app.run(
    host='127.0.0.1',
    port=8000,  # Change port here
    debug=True
)
```

### Production Deployment
For production, use a WSGI server like Gunicorn:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Environment Variables
Create a `.env` file in the project root:

```
FLASK_ENV=development
FLASK_DEBUG=True
MAX_FILE_SIZE=52428800  # 50MB in bytes
UPLOAD_FOLDER=input
OUTPUT_FOLDER=output
```

---

## Troubleshooting

### Issue: Port 5000 already in use
**Solution**: Change the port in `run_web.py` or kill the process using the port

**Windows**:
```powershell
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

**Mac/Linux**:
```bash
lsof -i :5000
kill -9 <PID>
```

### Issue: Tesseract not found
**Solution**: Install Tesseract OCR:

**Windows**: Download installer from https://github.com/UB-Mannheim/tesseract/wiki
**Mac**: `brew install tesseract`
**Linux**: `sudo apt-get install tesseract-ocr`

### Issue: Permission denied
**Solution**: Make the script executable:
```bash
chmod +x run_web.py
```

### Issue: Module not found
**Solution**: Install missing packages:
```bash
pip install flask pytesseract opencv-python pandas
```

---

## Performance Tips

1. **Batch Processing**: Upload multiple files at once for better efficiency
2. **File Size**: Keep files under 50MB for faster processing
3. **Image Quality**: Use clear, well-lit document scans
4. **Browser**: Use Chrome/Firefox for best performance

---

## Security Notes

⚠️ **Development Only**: This server is for development use only.

For production deployment:
- Use proper WSGI server (Gunicorn, uWSGI)
- Enable HTTPS/SSL
- Implement authentication
- Set proper CORS headers
- Validate all inputs
- Use environment variables for secrets

---

## Support & Documentation

- **README.md**: Project overview
- **QUICKSTART.md**: Quick setup guide
- **ARCHITECTURE.md**: System design details
- **ADVANCED.py**: Advanced examples
- **INSTALL.md**: Installation troubleshooting

---

## Keyboard Shortcuts

- **Tab Key**: Navigate between form fields
- **Enter**: Submit forms, start processing
- **Escape**: Close modals and dialogs
- **Ctrl+Shift+I**: Open browser developer tools (for debugging)

---

## File Upload Limits

- **Maximum file size**: 50 MB
- **Supported formats**: PDF, JPEG, PNG, BMP, TIFF
- **Concurrent uploads**: Unlimited (queued automatically)

---

Last Updated: 2024
