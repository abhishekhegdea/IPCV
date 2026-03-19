"""
Flask Web Application for Document Understanding System
Provides REST API and serves the web interface
"""
import os
import json
import logging
from pathlib import Path
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_file, send_from_directory
from werkzeug.utils import secure_filename
import threading
from queue import Queue

from config import INPUT_DIR, OUTPUT_DIR, LOGS_DIR
from main import DocumentProcessor

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOGS_DIR / f"web_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"),
    ]
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__, template_folder='templates', static_folder='static')
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
app.config['UPLOAD_FOLDER'] = str(INPUT_DIR)

# Allowed file extensions
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'bmp', 'tiff', 'pdf'}

# Global processing state
processing_state = {
    'is_processing': False,
    'progress': 0,
    'current_file': '',
    'results': None,
    'errors': []
}

# Process queue for background processing
process_queue = Queue()


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def process_documents_background():
    """Process documents in background thread"""
    try:
        processing_state['is_processing'] = True
        processing_state['progress'] = 0
        processing_state['errors'] = []
        
        processor = DocumentProcessor()
        results = processor.process_batch(INPUT_DIR)
        
        processing_state['results'] = {
            'total_processed': results['total_processed'],
            'successful': results['successful'],
            'failed': results['failed'],
            'documents_by_type': results['documents_by_type'],
            'csv_files': results['csv_files'],
            'summary_csv': results['summary_csv'],
            'excel_report': results['excel_report']
        }
        processing_state['progress'] = 100
        
        logger.info(f"Processing complete: {results['successful']} successful, {results['failed']} failed")
        
    except Exception as e:
        logger.error(f"Processing error: {str(e)}")
        processing_state['errors'].append(str(e))
        processing_state['progress'] = -1
    
    finally:
        processing_state['is_processing'] = False


@app.route('/')
def index():
    """Serve main page"""
    return render_template('index.html')


@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle file upload"""
    try:
        if 'files' not in request.files:
            return jsonify({'error': 'No files provided'}), 400
        
        files = request.files.getlist('files')
        uploaded = []
        errors = []
        
        for file in files:
            if file.filename == '':
                errors.append('Empty filename')
                continue
            
            if not allowed_file(file.filename):
                errors.append(f"{file.filename}: File type not allowed")
                continue
            
            try:
                filename = secure_filename(file.filename)
                # Add timestamp to avoid overwrites
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
                filename = timestamp + filename
                
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                
                uploaded.append(filename)
                logger.info(f"File uploaded: {filename}")
                
            except Exception as e:
                errors.append(f"{file.filename}: {str(e)}")
        
        return jsonify({
            'uploaded': uploaded,
            'errors': errors,
            'total': len(uploaded)
        }), 200
    
    except Exception as e:
        logger.error(f"Upload error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/process', methods=['POST'])
def process():
    """Start document processing"""
    try:
        if processing_state['is_processing']:
            return jsonify({'error': 'Processing already in progress'}), 400
        
        # Start processing in background thread
        thread = threading.Thread(target=process_documents_background)
        thread.daemon = True
        thread.start()
        
        return jsonify({'message': 'Processing started'}), 200
    
    except Exception as e:
        logger.error(f"Process error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/status')
def status():
    """Get processing status"""
    return jsonify({
        'is_processing': processing_state['is_processing'],
        'progress': processing_state['progress'],
        'current_file': processing_state['current_file'],
        'errors': processing_state['errors']
    }), 200


@app.route('/api/results')
def get_results():
    """Get processing results"""
    if processing_state['results']:
        return jsonify(processing_state['results']), 200
    return jsonify({'message': 'No results available'}), 200


@app.route('/api/files')
def list_files():
    """List uploaded files"""
    try:
        files = []
        for file in INPUT_DIR.glob('*'):
            if file.is_file() and allowed_file(file.name):
                files.append({
                    'name': file.name,
                    'size': file.stat().st_size,
                    'modified': file.stat().st_mtime
                })
        
        return jsonify({'files': files}), 200
    
    except Exception as e:
        logger.error(f"List files error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/delete-file/<filename>', methods=['DELETE'])
def delete_file(filename):
    """Delete uploaded file"""
    try:
        filepath = INPUT_DIR / secure_filename(filename)
        if filepath.exists():
            filepath.unlink()
            logger.info(f"File deleted: {filename}")
            return jsonify({'message': 'File deleted'}), 200
        return jsonify({'error': 'File not found'}), 404
    
    except Exception as e:
        logger.error(f"Delete error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/clear-input', methods=['POST'])
def clear_input():
    """Clear all input files"""
    try:
        count = 0
        for file in INPUT_DIR.glob('*'):
            if file.is_file() and allowed_file(file.name):
                file.unlink()
                count += 1
        
        logger.info(f"Cleared {count} files from input folder")
        return jsonify({'message': f'Cleared {count} files'}), 200
    
    except Exception as e:
        logger.error(f"Clear error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/download/<report_type>')
def download(report_type):
    """Download generated reports"""
    try:
        if report_type == 'summary':
            # Find latest summary CSV
            files = sorted(OUTPUT_DIR.glob('summary_*.csv'))
            if files:
                return send_file(files[-1], as_attachment=True)
        
        elif report_type == 'excel':
            # Find latest Excel report
            files = sorted(OUTPUT_DIR.glob('document_report_*.xlsx'))
            if files:
                return send_file(files[-1], as_attachment=True)
        
        return jsonify({'error': 'Report not found'}), 404
    
    except Exception as e:
        logger.error(f"Download error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/stats')
def get_stats():
    """Get system statistics"""
    try:
        # Count files
        input_count = len(list(INPUT_DIR.glob('*')))
        output_count = len(list(OUTPUT_DIR.glob('*.csv')))
        
        # Get disk space
        import shutil
        stat = shutil.disk_usage(str(OUTPUT_DIR))
        
        return jsonify({
            'input_files': input_count,
            'output_files': output_count,
            'disk_used': stat.used,
            'disk_free': stat.free,
            'disk_total': stat.total
        }), 200
    
    except Exception as e:
        logger.error(f"Stats error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/static/<path:filename>')
def serve_static(filename):
    """Serve static files"""
    return send_from_directory(app.static_folder, filename)


@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large error"""
    return jsonify({'error': 'File too large (max 50MB)'}), 413


@app.errorhandler(500)
def internal_error(error):
    """Handle internal server error"""
    logger.error(f"Internal error: {str(error)}")
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    logger.info("Starting Document Understanding System Web Application")
    # Development server (use production server like Gunicorn in production)
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)
