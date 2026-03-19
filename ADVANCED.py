"""
Advanced Configuration and Customization Examples
"""

# Example 1: Custom Document Type
# Add a new document type to the system

# In config.py, add to DOCUMENT_KEYWORDS:
CUSTOM_KEYWORDS = {
    "Purchase Order": [
        "purchase order", "po number", "po date", "vendor quote",
        "order confirmation", "procurement"
    ]
}

# In config.py, add CSV columns:
CUSTOM_CSV_COLUMNS = {
    "Purchase Order": [
        "file_name", "document_type", "po_number", "po_date",
        "vendor_name", "total_amount", "items", "delivery_date",
        "extraction_confidence", "validation_status", "errors"
    ]
}


# Example 2: Custom Extractor
# Create extractors/po_extractor.py

from extractors.base_extractor import BaseExtractor

class PurchaseOrderExtractor(BaseExtractor):
    def __init__(self):
        super().__init__()
        self.required_fields = ['po_number', 'po_date', 'total_amount']
    
    def extract(self, text: str):
        extracted = {
            'po_number': self._extract_po_number(text),
            'po_date': self._extract_po_date(text),
            'vendor_name': self._extract_vendor_name(text),
            'total_amount': self._extract_total_amount(text),
            'items': self._extract_items(text)
        }
        
        confidence = self.calculate_confidence(extracted, self.required_fields)
        extracted['extraction_confidence'] = confidence
        return extracted
    
    def _extract_po_number(self, text: str):
        labels = ['po number', 'purchase order no', 'po#']
        return self.find_field_value(text, labels) or ""
    
    # ... implement other extraction methods


# Example 3: Custom Validation Rules
# In validator.py, add custom validation

def _validate_purchase_order(self, data):
    errors = []
    
    if not data.get('po_number'):
        errors.append("Missing PO number")
    
    if not data.get('po_date'):
        errors.append("Missing PO date")
    
    # Custom business rule: PO amount should not exceed 1 million
    if data.get('total_amount', 0) > 1000000:
        errors.append("PO amount exceeds limit of 10 lakhs")
    
    return errors


# Example 4: Enhanced OCR with Multiple Engines
# Fallback to alternative OCR if primary fails

class EnhancedOCRExtractor(OCRExtractor):
    def extract_text(self, image_path: str):
        # Try primary OCR (Tesseract)
        result = super().extract_text(image_path)
        
        # If low confidence, try EasyOCR
        if result.get('confidence', 0) < 0.5:
            try:
                import easyocr
                reader = easyocr.Reader(['en'])
                image = self._load_image(image_path)
                
                results = reader.readtext(image)
                text = ' '.join([r[1] for r in results])
                
                result['text'] = text
                result['ocr_engine'] = 'EasyOCR'
                result['confidence'] = 0.8  # EasyOCR default
                
            except Exception as e:
                logger.warning(f"EasyOCR fallback failed: {e}")
        
        return result


# Example 5: Batch Processing with Parallel Execution
# For large volumes, process documents in parallel

from concurrent.futures import ThreadPoolExecutor, as_completed

class ParallelDocumentProcessor(DocumentProcessor):
    def process_batch(self, input_dir, max_workers=4):
        image_files = self._get_image_files(input_dir)
        
        all_results = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {
                executor.submit(self.process_document, f): f 
                for f in image_files
            }
            
            for future in tqdm(as_completed(futures), total=len(futures)):
                try:
                    result = future.result()
                    all_results.append(result)
                except Exception as e:
                    logger.error(f"Parallel processing error: {e}")
        
        return self._compile_results(all_results)


# Example 6: Database Integration
# Store results in database instead of CSV

import sqlite3

class DatabaseStorage:
    def __init__(self, db_path='documents.db'):
        self.conn = sqlite3.connect(db_path)
        self._create_tables()
    
    def _create_tables(self):
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_name TEXT,
                invoice_number TEXT,
                invoice_date TEXT,
                vendor_name TEXT,
                total_amount REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        # Create tables for other document types
    
    def store_invoice(self, data):
        self.conn.execute('''
            INSERT INTO invoices 
            (file_name, invoice_number, invoice_date, vendor_name, total_amount)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            data['file_name'],
            data['invoice_number'],
            data['invoice_date'],
            data['vendor_name'],
            data['total_amount']
        ))
        self.conn.commit()


# Example 7: REST API Integration
# Expose system as REST API

from flask import Flask, request, jsonify
import base64

app = Flask(__name__)
processor = DocumentProcessor()

@app.route('/process', methods=['POST'])
def process_document_api():
    """
    API endpoint to process a document
    
    Request:
    {
        "image_base64": "base64_encoded_image",
        "filename": "invoice.jpg"
    }
    
    Response:
    {
        "document_type": "Invoice",
        "extracted_data": {...},
        "confidence": 0.95
    }
    """
    try:
        data = request.json
        
        # Decode base64 image
        image_data = base64.b64decode(data['image_base64'])
        
        # Save temporarily
        temp_path = f"temp/{data['filename']}"
        with open(temp_path, 'wb') as f:
            f.write(image_data)
        
        # Process
        result = processor.process_document(Path(temp_path))
        
        return jsonify({
            'success': True,
            'document_type': result.get('document_type'),
            'extracted_data': result,
            'confidence': result.get('classification_confidence')
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


# Example 8: Email Integration
# Process documents from email attachments

import imaplib
import email
from email.header import decode_header

class EmailDocumentProcessor:
    def __init__(self, email_config):
        self.config = email_config
        self.processor = DocumentProcessor()
    
    def process_unread_emails(self):
        """Process all unread emails with attachments"""
        mail = imaplib.IMAP4_SSL(self.config['imap_server'])
        mail.login(self.config['email'], self.config['password'])
        mail.select('inbox')
        
        # Search for unread emails
        _, messages = mail.search(None, 'UNSEEN')
        
        for num in messages[0].split():
            _, msg = mail.fetch(num, '(RFC822)')
            email_body = msg[0][1]
            message = email.message_from_bytes(email_body)
            
            # Process attachments
            for part in message.walk():
                if part.get_content_maintype() == 'multipart':
                    continue
                if part.get('Content-Disposition') is None:
                    continue
                
                filename = part.get_filename()
                if filename and filename.lower().endswith(('.jpg', '.png', '.pdf')):
                    # Save and process
                    filepath = INPUT_DIR / filename
                    with open(filepath, 'wb') as f:
                        f.write(part.get_payload(decode=True))
                    
                    result = self.processor.process_document(filepath)
                    
                    # Send results back via email
                    self._send_results_email(result, message['From'])
        
        mail.close()
        mail.logout()


# Example 9: Cloud Storage Integration (AWS S3)
# Process documents from S3 bucket

import boto3

class S3DocumentProcessor:
    def __init__(self, bucket_name, aws_credentials):
        self.s3 = boto3.client('s3', **aws_credentials)
        self.bucket = bucket_name
        self.processor = DocumentProcessor()
    
    def process_s3_documents(self, prefix='incoming/'):
        """Process all documents in S3 bucket"""
        response = self.s3.list_objects_v2(
            Bucket=self.bucket,
            Prefix=prefix
        )
        
        for obj in response.get('Contents', []):
            key = obj['Key']
            
            # Download file
            local_path = f"temp/{Path(key).name}"
            self.s3.download_file(self.bucket, key, local_path)
            
            # Process
            result = self.processor.process_document(Path(local_path))
            
            # Upload results to S3
            result_key = f"processed/{Path(key).stem}_result.json"
            self.s3.put_object(
                Bucket=self.bucket,
                Key=result_key,
                Body=json.dumps(result)
            )
            
            # Move original to processed folder
            self.s3.copy_object(
                Bucket=self.bucket,
                CopySource={'Bucket': self.bucket, 'Key': key},
                Key=f"processed/{Path(key).name}"
            )
            self.s3.delete_object(Bucket=self.bucket, Key=key)


# Example 10: Machine Learning Enhancement
# Use ML model for better classification

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
import pickle

class MLDocumentClassifier(DocumentClassifier):
    def __init__(self, model_path='model.pkl'):
        super().__init__()
        
        # Load pre-trained model if exists
        try:
            with open(model_path, 'rb') as f:
                self.vectorizer = pickle.load(f)
                self.model = pickle.load(f)
            self.use_ml = True
        except:
            self.use_ml = False
    
    def classify(self, text):
        # Try ML model first
        if self.use_ml:
            features = self.vectorizer.transform([text])
            prediction = self.model.predict(features)[0]
            confidence = max(self.model.predict_proba(features)[0])
            
            if confidence > 0.7:
                return prediction, confidence, {'method': 'ML'}
        
        # Fallback to rule-based
        return super().classify(text)
    
    def train(self, training_data):
        """
        Train ML model on labeled data
        
        training_data: List of (text, label) tuples
        """
        texts, labels = zip(*training_data)
        
        self.vectorizer = TfidfVectorizer(max_features=1000)
        X = self.vectorizer.fit_transform(texts)
        
        self.model = MultinomialNB()
        self.model.fit(X, labels)
        
        # Save model
        with open('model.pkl', 'wb') as f:
            pickle.dump(self.vectorizer, f)
            pickle.dump(self.model, f)
        
        self.use_ml = True


# Example 11: Webhook Notifications
# Send notifications when processing completes

import requests

class NotificationService:
    def __init__(self, webhook_url):
        self.webhook_url = webhook_url
    
    def notify_processing_complete(self, results):
        """Send webhook notification"""
        payload = {
            'event': 'processing_complete',
            'total_documents': results['total_processed'],
            'successful': results['successful'],
            'failed': results['failed'],
            'document_types': results['documents_by_type'],
            'timestamp': datetime.now().isoformat()
        }
        
        try:
            response = requests.post(
                self.webhook_url,
                json=payload,
                timeout=10
            )
            response.raise_for_status()
        except Exception as e:
            logger.error(f"Webhook notification failed: {e}")


# Example 12: Scheduled Processing
# Set up automatic processing on schedule

from apscheduler.schedulers.blocking import BlockingScheduler

def scheduled_processing():
    """Run processing on schedule"""
    processor = DocumentProcessor()
    results = processor.process_batch()
    
    # Send notification
    notifier = NotificationService('https://your-webhook-url')
    notifier.notify_processing_complete(results)

# Run every day at 9 AM
scheduler = BlockingScheduler()
scheduler.add_job(scheduled_processing, 'cron', hour=9, minute=0)
scheduler.start()
