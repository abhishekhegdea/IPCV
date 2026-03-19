"""
Installation Verification Script
Run this to check if everything is set up correctly
"""
import sys
from pathlib import Path

def check_python_version():
    """Check Python version"""
    print("Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor} - Need 3.8+")
        return False

def check_tesseract():
    """Check Tesseract installation"""
    print("\nChecking Tesseract OCR...")
    try:
        import pytesseract
        from config import TESSERACT_PATH
        
        pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH
        version = pytesseract.get_tesseract_version()
        print(f"✓ Tesseract {version} - OK")
        return True
    except Exception as e:
        print(f"✗ Tesseract not found: {str(e)}")
        print("  Install from: https://github.com/UB-Mannheim/tesseract/wiki")
        return False

def check_dependencies():
    """Check required Python packages"""
    print("\nChecking Python dependencies...")
    
    required = [
        'pytesseract',
        'PIL',
        'cv2',
        'numpy',
        'pandas',
        'tqdm'
    ]
    
    all_ok = True
    for package in required:
        try:
            if package == 'PIL':
                __import__('PIL')
            elif package == 'cv2':
                __import__('cv2')
            else:
                __import__(package)
            print(f"✓ {package} - OK")
        except ImportError:
            print(f"✗ {package} - MISSING")
            all_ok = False
    
    return all_ok

def check_directories():
    """Check required directories"""
    print("\nChecking directories...")
    
    from config import INPUT_DIR, OUTPUT_DIR, LOGS_DIR, SEGREGATED_DIRS
    
    dirs = {
        'Input': INPUT_DIR,
        'Output': OUTPUT_DIR,
        'Logs': LOGS_DIR
    }
    
    all_ok = True
    for name, path in dirs.items():
        if path.exists():
            print(f"✓ {name} directory - OK")
        else:
            print(f"✗ {name} directory - MISSING")
            all_ok = False
    
    return all_ok

def check_modules():
    """Check if all project modules are present"""
    print("\nChecking project modules...")
    
    modules = [
        'config',
        'classifier',
        'ocr_extractor',
        'validator',
        'csv_generator',
        'main'
    ]
    
    all_ok = True
    for module in modules:
        try:
            __import__(module)
            print(f"✓ {module}.py - OK")
        except ImportError as e:
            print(f"✗ {module}.py - ERROR: {e}")
            all_ok = False
    
    return all_ok

def check_extractors():
    """Check extractor modules"""
    print("\nChecking extractors...")
    
    extractors = [
        'extractors.base_extractor',
        'extractors.invoice_extractor',
        'extractors.bill_extractor',
        'extractors.receipt_extractor',
        'extractors.pan_extractor',
        'extractors.gst_extractor'
    ]
    
    all_ok = True
    for extractor in extractors:
        try:
            __import__(extractor)
            print(f"✓ {extractor} - OK")
        except ImportError as e:
            print(f"✗ {extractor} - ERROR: {e}")
            all_ok = False
    
    return all_ok

def main():
    """Main verification"""
    print("="*60)
    print("DOCUMENT UNDERSTANDING SYSTEM - INSTALLATION VERIFICATION")
    print("="*60)
    
    checks = [
        ("Python Version", check_python_version),
        ("Tesseract OCR", check_tesseract),
        ("Dependencies", check_dependencies),
        ("Directories", check_directories),
        ("Core Modules", check_modules),
        ("Extractors", check_extractors)
    ]
    
    results = []
    for name, check_func in checks:
        results.append(check_func())
    
    print("\n" + "="*60)
    print("VERIFICATION SUMMARY")
    print("="*60)
    
    for (name, _), result in zip(checks, results):
        status = "✓ PASSED" if result else "✗ FAILED"
        print(f"{name}: {status}")
    
    print("="*60)
    
    if all(results):
        print("\n✓ ALL CHECKS PASSED!")
        print("\nYou're ready to use the system.")
        print("Next steps:")
        print("  1. Place documents in input_documents/")
        print("  2. Run: python main.py")
        print("  3. Check results in output/")
    else:
        print("\n✗ SOME CHECKS FAILED")
        print("\nPlease fix the issues above before running the system.")
        print("See INSTALL.md for detailed installation instructions.")
    
    print()

if __name__ == "__main__":
    main()
