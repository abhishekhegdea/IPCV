"""
Utility script for testing individual components
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from ocr_extractor import OCRExtractor
from classifier import DocumentClassifier
from validator import DataValidator

from extractors.invoice_extractor import InvoiceExtractor
from extractors.bill_extractor import BillExtractor
from extractors.receipt_extractor import ReceiptExtractor
from extractors.pan_extractor import PANExtractor
from extractors.gst_extractor import GSTExtractor


def test_ocr(image_path: str):
    """Test OCR extraction"""
    print("\n" + "="*60)
    print("TESTING OCR EXTRACTION")
    print("="*60)
    
    extractor = OCRExtractor()
    result = extractor.extract_text(image_path)
    
    print(f"\nExtracted Text ({len(result['text'])} chars):")
    print("-" * 60)
    print(result['text'][:500])  # First 500 chars
    print("-" * 60)
    print(f"Confidence: {result.get('confidence', 0):.2%}")
    
    return result


def test_classification(text: str):
    """Test document classification"""
    print("\n" + "="*60)
    print("TESTING CLASSIFICATION")
    print("="*60)
    
    classifier = DocumentClassifier()
    doc_type, confidence, details = classifier.classify(text)
    
    print(f"\nDocument Type: {doc_type}")
    print(f"Confidence: {confidence:.2%}")
    print(f"Matched Keywords: {details.get('matched_keywords', [])}")
    
    if details.get('all_scores'):
        print("\nAll Scores:")
        for dtype, score in sorted(details['all_scores'].items(), 
                                   key=lambda x: x[1], reverse=True):
            print(f"  {dtype}: {score}")
    
    return doc_type, confidence, details


def test_extraction(text: str, doc_type: str):
    """Test information extraction"""
    print("\n" + "="*60)
    print(f"TESTING {doc_type.upper()} EXTRACTION")
    print("="*60)
    
    extractors = {
        'Invoice': InvoiceExtractor(),
        'Bill': BillExtractor(),
        'Receipt': ReceiptExtractor(),
        'PAN Card': PANExtractor(),
        'GST Document': GSTExtractor()
    }
    
    extractor = extractors.get(doc_type)
    if not extractor:
        print(f"No extractor for {doc_type}")
        return None
    
    extracted = extractor.extract(text)
    
    print("\nExtracted Fields:")
    print("-" * 60)
    for key, value in extracted.items():
        if value and not isinstance(value, (list, dict)):
            print(f"{key}: {value}")
    print("-" * 60)
    print(f"Extraction Confidence: {extracted.get('extraction_confidence', 0):.2%}")
    
    return extracted


def test_validation(doc_type: str, extracted_data: dict):
    """Test data validation"""
    print("\n" + "="*60)
    print("TESTING VALIDATION")
    print("="*60)
    
    validator = DataValidator()
    is_valid, errors = validator.validate(doc_type, extracted_data)
    
    print(f"\nValidation Status: {'✓ VALID' if is_valid else '✗ INVALID'}")
    
    if errors:
        print("\nValidation Errors:")
        for i, error in enumerate(errors, 1):
            print(f"  {i}. {error}")
    else:
        print("\nNo validation errors found.")
    
    return is_valid, errors


def test_full_pipeline(image_path: str):
    """Test full processing pipeline"""
    print("\n" + "="*70)
    print(" " * 15 + "FULL PIPELINE TEST")
    print("="*70)
    print(f"Testing with: {Path(image_path).name}\n")
    
    # Step 1: OCR
    ocr_result = test_ocr(image_path)
    if not ocr_result.get('text'):
        print("\n✗ OCR extraction failed")
        return
    
    text = ocr_result['text']
    
    # Step 2: Classification
    doc_type, conf, details = test_classification(text)
    if doc_type == 'Unknown':
        print(f"\n✗ Could not classify document: {details.get('reason')}")
        return
    
    # Step 3: Extraction
    extracted = test_extraction(text, doc_type)
    if not extracted:
        print("\n✗ Extraction failed")
        return
    
    # Step 4: Validation
    is_valid, errors = test_validation(doc_type, extracted)
    
    # Summary
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    print(f"Document Type: {doc_type}")
    print(f"Classification Confidence: {conf:.2%}")
    print(f"Extraction Confidence: {extracted.get('extraction_confidence', 0):.2%}")
    print(f"Validation: {'✓ PASSED' if is_valid else '✗ FAILED'}")
    print("="*70 + "\n")


def main():
    """Main test function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Test document processing components')
    parser.add_argument('image_path', help='Path to image file to test')
    parser.add_argument('--component', choices=['ocr', 'classify', 'extract', 'validate', 'all'],
                       default='all', help='Component to test')
    
    args = parser.parse_args()
    
    if not Path(args.image_path).exists():
        print(f"Error: File not found: {args.image_path}")
        return
    
    if args.component == 'all':
        test_full_pipeline(args.image_path)
    elif args.component == 'ocr':
        test_ocr(args.image_path)
    else:
        # For other components, need OCR first
        extractor = OCRExtractor()
        result = extractor.extract_text(args.image_path)
        text = result.get('text', '')
        
        if args.component == 'classify':
            test_classification(text)
        elif args.component == 'extract':
            classifier = DocumentClassifier()
            doc_type, _, _ = classifier.classify(text)
            test_extraction(text, doc_type)
        elif args.component == 'validate':
            classifier = DocumentClassifier()
            doc_type, _, _ = classifier.classify(text)
            
            extractors = {
                'Invoice': InvoiceExtractor(),
                'Bill': BillExtractor(),
                'Receipt': ReceiptExtractor(),
                'PAN Card': PANExtractor(),
                'GST Document': GSTExtractor()
            }
            
            extractor = extractors.get(doc_type)
            if extractor:
                extracted = extractor.extract(text)
                test_validation(doc_type, extracted)


if __name__ == "__main__":
    main()
