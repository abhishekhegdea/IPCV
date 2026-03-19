#!/usr/bin/env python3
"""
Web Server Startup Script for Document Understanding System
Provides an easy way to launch the Flask web application
"""

import os
import sys
import webbrowser
import threading
import time
from pathlib import Path

def check_requirements():
    """Check if all required packages are installed"""
    # Map import names to package names
    required = {
        'flask': 'flask',
        'cv2': 'opencv-python',
        'pytesseract': 'pytesseract',
        'pandas': 'pandas'
    }
    missing = []
    
    for import_name, package_name in required.items():
        try:
            __import__(import_name)
        except ImportError:
            missing.append(package_name)
    
    if missing:
        print("❌ Missing required packages:", ', '.join(missing))
        print("Install with: pip install " + ' '.join(missing))
        sys.exit(1)

def open_browser():
    """Open browser after a short delay"""
    time.sleep(2)
    webbrowser.open('http://localhost:5000')

def main():
    """Main entry point"""
    # Get project root
    project_root = Path(__file__).parent.absolute()
    
    # Check requirements
    print("Checking requirements...")
    check_requirements()
    
    # Change to project directory
    os.chdir(project_root)
    
    # Import Flask app
    try:
        from app import app
        print("✓ Flask app loaded successfully")
    except ImportError as e:
        print(f"❌ Failed to import Flask app: {e}")
        sys.exit(1)
    
    # Create necessary directories
    for directory in ['input', 'output', 'logs']:
        path = project_root / directory
        path.mkdir(exist_ok=True)
    
    print("\n" + "="*50)
    print("Document Understanding System - Web Server")
    print("="*50)
    print(f"\n📁 Project Root: {project_root}")
    print(f"🔗 Server URL: http://localhost:5000")
    print("\nStarting server...")
    print("(Press Ctrl+C to stop)\n")
    
    # Open browser in background thread
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()
    
    # Start Flask app
    try:
        app.run(
            host='127.0.0.1',
            port=5000,
            debug=True,
            use_reloader=False
        )
    except KeyboardInterrupt:
        print("\n\n✓ Server stopped")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Server error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
