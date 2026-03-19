"""
ML-based Field Extraction Trainer for Document Understanding
Trains separate extractors for each document type
"""
import json
import pickle
from pathlib import Path
from typing import Dict, List, Tuple
import logging
from collections import defaultdict

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline

logger = logging.getLogger(__name__)

class FieldExtractionTrainer:
    """Train ML-based field extractors for different document types"""
    
    def __init__(self):
        self.model_dir = Path(__file__).parent / "models" / "extractors"
        self.model_dir.mkdir(parents=True, exist_ok=True)
        self.extractors = {}
    
    def generate_invoice_extraction_data(self) -> List[Dict]:
        """Generate training data for invoice field extraction"""
        return [
            {
                "text": "Invoice Number: INV-2024-001",
                "field": "invoice_number",
                "value": "INV-2024-001"
            },
            {
                "text": "Date: 15-Jan-2024",
                "field": "invoice_date",
                "value": "15-Jan-2024"
            },
            {
                "text": "Total Amount: ₹11800",
                "field": "total_amount",
                "value": "11800"
            },
            {
                "text": "From: Thompson & Sons, 456 Industrial Park, Mumbai",
                "field": "vendor_name",
                "value": "Thompson & Sons"
            },
            {
                "text": "GSTIN: 12345670 00070007",
                "field": "gstin",
                "value": "12345670 00070007"
            },
        ]
    
    def generate_bill_extraction_data(self) -> List[Dict]:
        """Generate training data for bill field extraction"""
        return [
            {
                "text": "Customer Account Number: DELHI-12345-6789",
                "field": "account_number",
                "value": "DELHI-12345-6789"
            },
            {
                "text": "Billing Period: Jan 2024",
                "field": "billing_period",
                "value": "Jan 2024"
            },
            {
                "text": "Units Consumed: 570 units",
                "field": "consumption",
                "value": "570"
            },
            {
                "text": "Total Amount Due: ₹5,545",
                "field": "total_amount",
                "value": "5545"
            },
            {
                "text": "Due Date: 25-Jan-2024",
                "field": "due_date",
                "value": "25-Jan-2024"
            },
        ]
    
    def generate_receipt_extraction_data(self) -> List[Dict]:
        """Generate training data for receipt field extraction"""
        return [
            {
                "text": "Receipt No: RCP-2024-001",
                "field": "receipt_number",
                "value": "RCP-2024-001"
            },
            {
                "text": "Date: 15-Jan-2024",
                "field": "receipt_date",
                "value": "15-Jan-2024"
            },
            {
                "text": "Amount: ₹50,000 (Fifty Thousand Only)",
                "field": "amount",
                "value": "50000"
            },
            {
                "text": "Payment Method: NEFT",
                "field": "payment_method",
                "value": "NEFT"
            },
            {
                "text": "Received From: Sharma Textiles",
                "field": "received_from",
                "value": "Sharma Textiles"
            },
        ]
    
    def get_all_extraction_data(self) -> Dict[str, List[Dict]]:
        """Get all extraction training data"""
        return {
            "Invoice": self.generate_invoice_extraction_data(),
            "Bill": self.generate_bill_extraction_data(),
            "Receipt": self.generate_receipt_extraction_data(),
        }
    
    def train_field_classifier(self, doc_type: str, training_data: List[Dict]):
        """Train a field classifier for specific document type"""
        print(f"\nTraining field extractor for {doc_type}...")
        
        texts = [item['text'] for item in training_data]
        fields = [item['field'] for item in training_data]
        
        # Create and train pipeline
        pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(max_features=100, ngram_range=(1, 2))),
            ('classifier', RandomForestClassifier(n_estimators=50, random_state=42))
        ])
        
        pipeline.fit(texts, fields)
        
        self.extractors[doc_type] = {
            'pipeline': pipeline,
            'data': training_data
        }
        
        # Save model
        model_file = self.model_dir / f"{doc_type.lower().replace(' ', '_')}_field_extractor.pkl"
        with open(model_file, 'wb') as f:
            pickle.dump(pipeline, f)
        
        print(f"✓ {doc_type} field extractor trained and saved")
    
    def train_all(self):
        """Train all field extractors"""
        print("="*70)
        print("FIELD EXTRACTION ML TRAINING")
        print("="*70)
        
        all_data = self.get_all_extraction_data()
        
        for doc_type, training_data in all_data.items():
            self.train_field_classifier(doc_type, training_data)
        
        print(f"\n✓ All extractors trained and saved to {self.model_dir}")
    
    def extract_field(self, doc_type: str, text: str) -> Tuple[str, float]:
        """Extract field from text using trained model"""
        if doc_type not in self.extractors:
            return None, 0.0
        
        pipeline = self.extractors[doc_type]['pipeline']
        field = pipeline.predict([text])[0]
        confidence = max(pipeline.predict_proba([text])[0])
        
        return field, confidence

def main():
    """Main training function"""
    trainer = FieldExtractionTrainer()
    trainer.train_all()

if __name__ == "__main__":
    main()
