"""
Document Classifier Module
Classifies financial documents into predefined categories using rule-based approach
"""
import re
from typing import Dict, Tuple
import logging
from config import DOCUMENT_KEYWORDS, CLASSIFICATION_CONFIDENCE_THRESHOLD

logger = logging.getLogger(__name__)


class DocumentClassifier:
    """
    Classifies documents based on extracted text and keyword matching
    """
    
    def __init__(self):
        self.keywords = DOCUMENT_KEYWORDS
        self.confidence_threshold = CLASSIFICATION_CONFIDENCE_THRESHOLD
    
    def classify(self, text: str) -> Tuple[str, float, Dict]:
        """
        Classify document based on extracted text
        
        Args:
            text: Extracted text from document
            
        Returns:
            Tuple of (document_type, confidence_score, details)
        """
        if not text or len(text.strip()) < 10:
            logger.warning("Insufficient text for classification")
            return "Unknown", 0.0, {"reason": "Insufficient text extracted"}
        
        # Normalize text for better matching
        text_lower = text.lower()
        text_normalized = re.sub(r'\s+', ' ', text_lower)
        
        # Score each document type
        scores = {}
        matched_keywords = {}
        
        for doc_type, keywords in self.keywords.items():
            score = 0
            matches = []
            
            for keyword in keywords:
                keyword_lower = keyword.lower()
                # Count occurrences of keyword
                count = text_normalized.count(keyword_lower)
                if count > 0:
                    # Weight keywords differently based on importance
                    weight = self._get_keyword_weight(keyword, doc_type)
                    score += count * weight
                    matches.append(keyword)
            
            scores[doc_type] = score
            matched_keywords[doc_type] = matches
        
        # Determine the best match
        if not scores or max(scores.values()) == 0:
            logger.info("No keywords matched - classifying as Unknown")
            return "Unknown", 0.0, {
                "reason": "No matching keywords found",
                "text_preview": text[:200]
            }
        
        # Get the document type with highest score
        best_type = max(scores, key=scores.get)
        best_score = scores[best_type]
        
        # Normalize confidence score (0-1 range)
        total_score = sum(scores.values())
        confidence = best_score / total_score if total_score > 0 else 0.0
        
        # Apply additional validation rules
        confidence, best_type = self._apply_validation_rules(
            text_normalized, best_type, confidence, matched_keywords[best_type]
        )
        
        details = {
            "matched_keywords": matched_keywords[best_type],
            "all_scores": scores,
            "confidence": confidence
        }
        
        # Check if confidence meets threshold
        if confidence < self.confidence_threshold:
            logger.warning(
                f"Low confidence classification: {best_type} ({confidence:.2f})"
            )
            return "Unknown", confidence, {
                **details,
                "reason": f"Low confidence ({confidence:.2f}) for {best_type}"
            }
        
        logger.info(
            f"Document classified as {best_type} with confidence {confidence:.2f}"
        )
        return best_type, confidence, details
    
    def _get_keyword_weight(self, keyword: str, doc_type: str) -> float:
        """
        Assign weights to keywords based on their importance
        
        Args:
            keyword: The keyword to weight
            doc_type: The document type
            
        Returns:
            Weight value (float)
        """
        # High-importance keywords get higher weights
        high_importance = {
            "Invoice": ["tax invoice", "invoice number", "invoice no"],
            "Bill": ["utility bill", "bill number"],
            "Receipt": ["payment receipt", "receipt number"],
            "PAN Card": ["permanent account number", "income tax department"],
            "GST Document": ["gstin", "goods and services tax"]
        }
        
        if keyword in high_importance.get(doc_type, []):
            return 3.0
        elif len(keyword.split()) > 1:  # Multi-word keywords
            return 2.0
        else:
            return 1.0
    
    def _apply_validation_rules(
        self, text: str, doc_type: str, confidence: float, matched_keywords: list
    ) -> Tuple[float, str]:
        """
        Apply additional validation rules to improve classification accuracy
        
        Args:
            text: Normalized text
            doc_type: Classified document type
            confidence: Initial confidence score
            matched_keywords: List of matched keywords
            
        Returns:
            Tuple of (adjusted_confidence, adjusted_doc_type)
        """
        # PAN Card specific validation
        if doc_type == "PAN Card":
            # Check for PAN number pattern
            pan_pattern = r'[a-z]{5}[0-9]{4}[a-z]{1}'
            if re.search(pan_pattern, text):
                confidence = min(confidence + 0.2, 1.0)
            # Check for "income tax" mention
            if "income tax" in text:
                confidence = min(confidence + 0.1, 1.0)
        
        # GST Document specific validation
        elif doc_type == "GST Document":
            # Check for GSTIN pattern
            gstin_pattern = r'[0-9]{2}[a-z]{5}[0-9]{4}[a-z]{1}[1-9a-z]{1}z[0-9a-z]{1}'
            if re.search(gstin_pattern, text):
                confidence = min(confidence + 0.2, 1.0)
            # Check for tax-related keywords
            tax_keywords = ["cgst", "sgst", "igst"]
            tax_count = sum(1 for kw in tax_keywords if kw in text)
            if tax_count >= 2:
                confidence = min(confidence + 0.15, 1.0)
        
        # Invoice vs Bill disambiguation
        elif doc_type == "Invoice":
            # If "utility" or "electricity" is present, it's likely a bill
            if any(word in text for word in ["utility", "electricity", "water bill"]):
                doc_type = "Bill"
        
        # Receipt validation
        elif doc_type == "Receipt":
            # Receipts typically have payment-related keywords
            payment_keywords = ["received", "payment", "paid", "cash", "transaction"]
            payment_count = sum(1 for kw in payment_keywords if kw in text)
            if payment_count >= 2:
                confidence = min(confidence + 0.1, 1.0)
        
        return confidence, doc_type
    
    def get_classification_explanation(
        self, doc_type: str, confidence: float, details: Dict
    ) -> str:
        """
        Generate human-readable explanation for classification
        
        Args:
            doc_type: Classified document type
            confidence: Confidence score
            details: Classification details
            
        Returns:
            Explanation string
        """
        explanation = f"Document classified as '{doc_type}' with {confidence:.2%} confidence.\n"
        
        if details.get("matched_keywords"):
            explanation += f"Matched keywords: {', '.join(details['matched_keywords'])}\n"
        
        if details.get("all_scores"):
            explanation += "Score breakdown:\n"
            for dtype, score in sorted(
                details['all_scores'].items(), key=lambda x: x[1], reverse=True
            ):
                explanation += f"  - {dtype}: {score}\n"
        
        if details.get("reason"):
            explanation += f"Note: {details['reason']}\n"
        
        return explanation
