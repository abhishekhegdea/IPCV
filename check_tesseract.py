"""
Tesseract OCR Installation Checker
Diagnoses OCR issues and provides installation guidance
"""

import sys
import subprocess
from pathlib import Path

def check_tesseract():
    """Check if Tesseract is properly installed"""
    print("="*60)
    print("TESSERACT OCR DIAGNOSTIC TOOL")
    print("="*60)
    print()
    
    # Check 1: Try to import pytesseract
    print("✓ Checking pytesseract package...")
    try:
        import pytesseract
        print("  ✓ pytesseract is installed")
    except ImportError:
        print("  ✗ pytesseract NOT installed")
        print("  → Run: pip install pytesseract")
        return False
    
    # Check 2: Try to find tesseract executable
    print("\n✓ Checking Tesseract executable...")
    
    common_paths = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        r"C:\Tesseract-OCR\tesseract.exe",
    ]
    
    found = False
    for path in common_paths:
        if Path(path).exists():
            print(f"  ✓ Found at: {path}")
            found = True
            break
    
    if not found:
        print("  ✗ Tesseract executable NOT FOUND in common locations")
        print("\n" + "="*60)
        print("TESSERACT IS NOT INSTALLED!")
        print("="*60)
        print("\nTo fix this:")
        print("1. Download from: https://github.com/UB-Mannheim/tesseract/wiki")
        print("2. Run the installer")
        print("3. Install to: C:\\Program Files\\Tesseract-OCR\\")
        print("4. Restart your computer")
        print("5. Run this script again to verify")
        print()
        return False
    
    # Check 3: Try to run tesseract
    print("\n✓ Testing Tesseract execution...")
    try:
        result = subprocess.run(
            ['tesseract', '--version'],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            version = result.stdout.split('\n')[0]
            print(f"  ✓ {version}")
            print("\n" + "="*60)
            print("✓✓✓ TESSERACT IS WORKING CORRECTLY! ✓✓✓")
            print("="*60)
            print("\nYou can now process documents successfully!")
            print("Run: python run_web.py")
            return True
        else:
            print(f"  ✗ Tesseract command failed: {result.stderr}")
            return False
    except FileNotFoundError:
        print("  ✗ 'tesseract' command not found in PATH")
        print("\nTesseract is installed but not in your system PATH.")
        print("Solution: Add to PATH or restart your computer")
        return False
    except Exception as e:
        print(f"  ✗ Error running tesseract: {e}")
        return False

def test_ocr_on_sample():
    """Test OCR on a sample image if available"""
    try:
        import pytesseract
        from PIL import Image
        import os
        
        # Look for a sample image
        input_dir = Path("input_documents")
        if not input_dir.exists():
            return
        
        images = list(input_dir.glob("*.jpg")) + list(input_dir.glob("*.png"))
        if not images:
            return
        
        print("\n✓ Testing OCR on sample image...")
        sample = images[0]
        
        try:
            img = Image.open(sample)
            text = pytesseract.image_to_string(img)
            
            if text.strip():
                print(f"  ✓ OCR SUCCESS! Extracted {len(text)} characters from {sample.name}")
                print(f"  Preview: {text[:100]}...")
            else:
                print(f"  ⚠ OCR returned empty text from {sample.name}")
                print("  This might be a low-quality image or wrong format")
        except Exception as e:
            print(f"  ✗ OCR test failed: {e}")
    
    except ImportError:
        pass

if __name__ == "__main__":
    success = check_tesseract()
    
    if success:
        test_ocr_on_sample()
    
    print()
    input("Press Enter to exit...")
