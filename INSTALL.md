# Installation and Setup Guide

## Prerequisites

1. **Python 3.8 or higher**
   - Download from: https://www.python.org/downloads/

2. **Tesseract OCR**
   - **Windows**: Download installer from https://github.com/UB-Mannheim/tesseract/wiki
     - Install to `C:\Program Files\Tesseract-OCR\`
     - Add to PATH during installation
   - **Linux**: `sudo apt-get install tesseract-ocr`
   - **macOS**: `brew install tesseract`

## Step-by-Step Installation

### 1. Verify Tesseract Installation

Open a terminal/command prompt and run:
```bash
tesseract --version
```

You should see Tesseract version information. If not, reinstall and ensure it's in your PATH.

### 2. Install Python Dependencies

Open a terminal in the project directory and run:

```bash
pip install -r requirements.txt
```

This will install all required Python packages.

### 3. Verify Installation

Run the test utility to verify everything is installed:

```bash
python test_utils.py --help
```

You should see the help message without errors.

### 4. Configure Tesseract Path (if needed)

If Tesseract is installed in a non-standard location, edit `config.py`:

```python
TESSERACT_PATH = r"C:\Your\Custom\Path\tesseract.exe"
```

## Common Installation Issues

### Issue 1: Tesseract not found

**Error**: `TesseractNotFoundError`

**Solution**:
1. Verify Tesseract is installed: `tesseract --version`
2. Update `TESSERACT_PATH` in `config.py` with the correct path
3. On Windows, check: `C:\Program Files\Tesseract-OCR\tesseract.exe`

### Issue 2: Missing Python package

**Error**: `ModuleNotFoundError: No module named 'xyz'`

**Solution**:
```bash
pip install xyz
```

Or reinstall all requirements:
```bash
pip install -r requirements.txt --force-reinstall
```

### Issue 3: OpenCV issues on Windows

**Error**: Issues with `cv2` or `opencv-python`

**Solution**:
```bash
pip uninstall opencv-python
pip install opencv-python-headless
```

### Issue 4: Permission errors

**Error**: Permission denied when installing packages

**Solution**:
```bash
pip install -r requirements.txt --user
```

Or use a virtual environment (recommended):
```bash
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
```

## Virtual Environment (Recommended)

Using a virtual environment isolates the project dependencies:

### Windows
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Linux/Mac
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

To deactivate:
```bash
deactivate
```

## Testing Installation

1. Place a test document in `input_documents/` folder
2. Run:
   ```bash
   python test_utils.py input_documents/your_test_file.jpg
   ```
3. Check the output for errors

## Optional: Enhanced OCR with EasyOCR

For better accuracy with noisy documents, install EasyOCR:

```bash
pip install easyocr
```

**Note**: EasyOCR is large (~500MB) and requires a GPU for optimal performance.

## Need Help?

If you encounter issues:

1. Check the logs in the `logs/` directory
2. Verify all prerequisites are installed
3. Try with a simple, clear document first
4. Check that input images are valid and readable

## Next Steps

Once installation is complete:
1. Place your documents in `input_documents/`
2. Run `python main.py`
3. Check results in `output/` directory
