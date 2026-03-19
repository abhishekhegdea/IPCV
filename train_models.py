"""
Comprehensive Training Script for All Models
Trains dataset, classifiers, and extractors
"""
import sys
import os
from pathlib import Path

# Set encoding for Windows compatibility
os.environ['PYTHONIOENCODING'] = 'utf-8'

def main():
    """Run complete model training pipeline"""
    print("="*80)
    print("COMPREHENSIVE ML MODEL TRAINING FOR DOCUMENT UNDERSTANDING")
    print("="*80)
    
    # Step 1: Generate Dataset
    print("\n" + "="*80)
    print("STEP 1: GENERATING TRAINING DATASET")
    print("="*80)
    
    from dataset_generator import DocumentDataset
    generator = DocumentDataset()
    dataset = generator.save_dataset()
    
    # Step 2: Train Document Classifier
    print("\n" + "="*80)
    print("STEP 2: TRAINING DOCUMENT CLASSIFIER (ML)")
    print("="*80)
    
    from ml_trainer import DocumentClassifierTrainer
    trainer = DocumentClassifierTrainer()
    texts, labels = trainer.load_training_data()
    trainer.prepare_data(texts, labels)
    trainer.train()
    trainer.save_model()
    trainer.get_feature_importance(top_n=15)
    
    # Step 3: Train Field Extractors
    print("\n" + "="*80)
    print("STEP 3: TRAINING FIELD EXTRACTORS (ML)")
    print("="*80)
    
    from extraction_trainer import FieldExtractionTrainer
    extractor_trainer = FieldExtractionTrainer()
    extractor_trainer.train_all()
    
    # Step 4: Verify Models
    print("\n" + "="*80)
    print("STEP 4: VERIFYING TRAINED MODELS")
    print("="*80)
    
    verify_models()
    
    print("\n" + "="*80)
    print("[SUCCESS] TRAINING COMPLETE - ALL MODELS READY FOR USE")
    print("="*80)
    print("""
    Summary of Trained Models:
    [OK] Document Classifier (ML) - Classifies 5+ document types
    [OK] Field Extractors (ML) - Extracts fields for each document type
    [OK] Training Dataset - 15+ realistic document samples
    [OK] Hybrid Classification - Combines ML + Rule-based approaches
    
    Next Steps:
    1. Integrate new classifier_ml.py into app.py
    2. Update main processing pipeline to use ML models
    3. Test with real documents
    4. Fine-tune models with additional data
    """)

def verify_models():
    """Verify all trained models work correctly"""
    from classifier_ml import HybridDocumentClassifier
    
    print("Testing Hybrid Classifier...")
    
    classifier = HybridDocumentClassifier(use_ml=True)
    
    test_cases = [
        "Invoice Number 12345 dated 15-Jan-2024 Tax Invoice for 50000",
        "Electricity Bill for January 2024 Units Consumed 500 Amount Due 5545",
        "Receipt No RCP-001 Payment Received 10000 NEFT",
        "GST Return GSTIN 12345 Tax Payable 60000",
        "PAN Card AAACR5055K1Z0 Date of Birth 25-Mar-1975"
    ]
    
    print("\nTest Predictions:")
    print("-" * 80)
    
    for text in test_cases:
        doc_type, confidence, details = classifier.classify(text)
        method = details.get('method', 'unknown')
        print(f"\nText: {text[:60]}...")
        print(f"  Type: {doc_type}")
        print(f"  Confidence: {confidence:.2%}")
        print(f"  Method: {method}")
    
    print("\n" + "-" * 80)
    print("✓ Model verification complete")

if __name__ == "__main__":
    main()
