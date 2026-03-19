# 🚀 Quick Start Guide - Document Understanding Web Application

## Start in 30 Seconds

### 1. Open Terminal
Navigate to the project folder:
```bash
cd d:\OneDrive\Desktop\IPCV
```

### 2. Run Server
```bash
python run_web.py
```

### 3. Browser Opens Automatically
The application launches at **http://localhost:5000**

---

## 📊 Using the Application

### Upload Documents
1. **Click "Upload" tab** in the sidebar
2. **Drag & drop files** OR click to browse
3. Supported formats: PDF, JPEG, PNG, BMP, TIFF
4. Max file size: 50 MB each

### Process Documents
1. **Click "Processing" tab**
2. **Click "Start Processing"** button
3. **Watch real-time progress**:
   - Progress bar with percentage
   - Current file being processed
   - Pipeline stage indicators
4. **Wait for completion** (usually 10-60 seconds per document)

### View Results
1. **Click "Results" tab**
2. **See Summary Stats**:
   - Total documents processed
   - Success rate
   - Document count by type
3. **Download Reports**:
   - CSV (spreadsheet format)
   - Excel (workbook with sheets)
   - JSON (data format)

### Manage Files
1. **Click "Upload" tab**
2. **Delete Individual Files**: Click "Delete" on any file
3. **Clear All Files**: Click "Clear Input Folder" button

---

## 📋 Document Types Supported

| Type | Fields Extracted |
|------|-----------------|
| **Invoice** | Number, Date, Vendor, Customer, Amount, Tax, Items |
| **Bill** | Number, Date, Biller, Amount, Due Date, Period |
| **Receipt** | Number, Date, From, Amount, Payment Mode |
| **PAN Card** | Number, Name, Father's Name, DOB |
| **GST Document** | GSTIN, Invoice, Tax Amount, HSN Codes |

---

## ⚙️ Settings & Configuration

### Change Confidence Threshold
1. **Click "Settings" tab**
2. **Adjust slider**: 0-100%
   - Lower: More documents classified (may include errors)
   - Higher: Fewer documents classified (higher accuracy)

### Clear Data
- **Clear Input Folder**: Delete uploaded documents
- **Clear Output Folder**: Delete generated reports

---

## 💡 Tips & Tricks

### For Best Results
✓ Use clear, well-lit document scans
✓ Ensure documents are properly oriented
✓ Upload one document at a time initially
✓ Check logs if processing fails

### Batch Processing
- Upload 5-10 files at once
- Click "Start Processing"
- System processes all automatically

### Export Data
- Download **CSV** for Excel/Google Sheets
- Download **Excel** for formatted reports
- Download **JSON** for integrations

---

## 🔧 Troubleshooting

### Server Won't Start
```bash
# Check if port is in use
netstat -ano | findstr :5000

# Kill the process
taskkill /PID <number> /F

# Try again
python run_web.py
```

### Browser Shows Error
- **Refresh the page**: Press F5
- **Clear cache**: Ctrl+Shift+Delete
- **Check console**: Press F12 for developer tools

### File Upload Fails
✗ File larger than 50MB → Use smaller file
✗ Unsupported format → Convert to PDF/JPEG/PNG
✗ Corrupted file → Try re-scanning

### Processing Stuck
- **Wait 1-2 minutes** (processing takes time)
- **Check browser console** (F12) for errors
- **Check logs folder** for detailed error messages

---

## 📁 Output Files

After processing, find results in `output/` folder:

```
output/
├── invoices/           # Invoice documents
├── bills/              # Bill documents
├── receipts/           # Receipt documents
├── pan_cards/          # PAN card documents
├── gst_documents/      # GST documents
├── unknown/            # Unclassified documents
├── summary.csv         # Summary of all documents
├── invoices.csv        # Invoice details
├── bills.csv           # Bill details
└── [date]_report.xlsx  # Excel report
```

---

## 🌐 Web Interface Layout

### Sidebar Menu
- 📊 **Dashboard** - Overview and statistics
- 📁 **Upload** - File management
- ⚙️ **Processing** - Start/stop processing
- 📈 **Results** - View results and download
- ⚙️ **Settings** - Configure system

### Dashboard Features
- Files ready for processing
- Documents processed count
- Success rate percentage
- Quick action buttons

### Processing Tab Features
- Start/Stop buttons
- Real-time progress bar
- Pipeline visualization (5 stages)
- Current file information
- Error message display

### Results Tab Features
- Summary statistics grid
- Document type pie chart
- Download buttons (CSV/Excel/JSON)
- Detailed breakdown by type

---

## 📞 Need Help?

Check these files for more information:
1. **README.md** - Project overview
2. **WEB_SERVER_GUIDE.md** - Complete guide
3. **FRONTEND_IMPLEMENTATION.md** - Implementation details
4. **logs/** folder - System logs and errors

---

## 🎯 Common Workflows

### Workflow 1: Single Document
```
1. Upload → 2. Process → 3. Download CSV → 4. Done
```

### Workflow 2: Batch Processing
```
1. Upload 5 files → 2. Process → 3. Download Excel → 4. Analyze
```

### Workflow 3: Daily Processing
```
1. Upload folder → 2. Process → 3. Download Report → 4. Email results
```

---

## 🔒 Important Notes

⚠️ **Development Server**: For local use only
⚠️ **Not for Production**: Use proper server for deployment
⚠️ **Data Privacy**: Keep sensitive documents secure
⚠️ **Backup Results**: Download and backup important reports

---

## ✨ Features at a Glance

- ✅ Intelligent document classification
- ✅ Automatic information extraction
- ✅ Data validation and verification
- ✅ Multiple export formats
- ✅ Real-time progress tracking
- ✅ Error recovery and logging
- ✅ Professional web interface
- ✅ Mobile-responsive design
- ✅ Batch processing support
- ✅ Comprehensive documentation

---

**Enjoy using the Document Understanding System!** 🎉

Last Updated: January 2026
