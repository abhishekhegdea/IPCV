"""
Hybrid Document Classifier - Combines Rule-Based and ML approaches
"""
import pickle
from pathlib import Path
from typing import Dict, Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class HybridDocumentClassifier:
    """
    Combines rule-based and ML-based classification for better accuracy
    Falls back to rule-based if ML model fails
    """
    
    def __init__(self, use_ml: bool = True):
        self.use_ml = use_ml
        self.ml_model = None
        self.label_decoder = None
        self.model_dir = Path(__file__).parent / "models"
        
        # Rule-based keywords (fallback)
        self.keywords = {
            "Invoice": [
                "invoice", "invoice no", "invoice number", "invoice date",
                "tax invoice", "commercial invoice", "proforma invoice",
                "bill to", "ship to", "invoice #"
            ],
            "Bill": [
                "bill", "billing", "amount due", "bill number", "bill date",
                "utility bill", "electricity bill", "water bill", "phone bill",
                "meter reading", "consumption", "billing period"
            ],
            "Receipt": [
                "receipt", "payment receipt", "receipt no", "received from",
                "received date", "payment method", "transaction id"
            ],
            "GST Document": [
                "gst", "gstin", "gstr", "tax return", "return period",
                "taxable supplies", "igst", "cgst", "sgst"
            ],
            "PAN Card": [
                "pan", "pan card", "father's name", "date of birth",
                "aadhar", "pan status"
            ]
        }
        
        if use_ml:
            self._load_ml_model()
    
    def _load_ml_model(self):
        """Load pre-trained ML model"""
        try:
            model_file = self.model_dir / "document_classifier_model.pkl"
            decoder_file = self.model_dir / "label_decoder.pkl"
            
            if model_file.exists() and decoder_file.exists():
                with open(model_file, 'rb') as f:
                    self.ml_model = pickle.load(f)
                
                with open(decoder_file, 'rb') as f:
                    self.label_decoder = pickle.load(f)
                
                logger.info("✓ ML model loaded successfully")
            else:
                logger.warning("ML model files not found, using rule-based classification only")
                self.ml_model = None
        except Exception as e:
            logger.warning(f"Failed to load ML model: {e}, using rule-based classification")
            self.ml_model = None
    
    def classify(self, text: str) -> Tuple[str, float, Dict]:
        """
        Classify document using ML if available, fallback to rule-based
        
        Args:
            text: Extracted document text
            
        Returns:
            Tuple of (document_type, confidence_score, details)
        """
        if not text or len(text.strip()) < 10:
            logger.warning("Insufficient text for classification")
            return "Unknown", 0.0, {"reason": "Insufficient text extracted"}
        
        # Try ML classification first
        if self.ml_model and self.label_decoder:
            try:
                ml_type, ml_confidence = self._classify_with_ml(text)
                
                # Validate with rule-based
                rule_type, rule_confidence = self._classify_with_rules(text)
                
                details = {
                    "method": "hybrid",
                    "ml_prediction": ml_type,
                    "ml_confidence": ml_confidence,
                    "rule_prediction": rule_type,
                    "rule_confidence": rule_confidence,
                    "matched_keywords": self._get_matched_keywords(text, ml_type)
                }
                
                # If ML and rules agree, use ML. Otherwise use higher confidence
                if ml_type == rule_type:
                    logger.info(f"ML and rule-based both predict: {ml_type}")
                    return ml_type, ml_confidence, details
                else:
                    # Use whichever has higher confidence
                    if ml_confidence >= rule_confidence:
                        logger.info(f"Using ML prediction: {ml_type} ({ml_confidence:.2%})")
                        return ml_type, ml_confidence, details
                    else:
                        logger.info(f"Using rule-based prediction: {rule_type} ({rule_confidence:.2%})")
                        return rule_type, rule_confidence, details
            
            except Exception as e:
                logger.error(f"ML classification failed: {e}, falling back to rules")
        
        # Fallback to rule-based classification
        return self._classify_with_rules(text)
    
    def _classify_with_ml(self, text: str) -> Tuple[str, float]:
        """Classify using ML model"""
        try:
            probabilities = self.ml_model.predict_proba([text])[0]
            predicted_class = self.ml_model.predict([text])[0]
            confidence = probabilities[predicted_class]
            
            doc_type = self.label_decoder[predicted_class]
            return doc_type, float(confidence)
        except Exception as e:
            raise Exception(f"ML prediction failed: {e}")
    
    def _classify_with_rules(self, text: str) -> Tuple[str, float, Dict]:
        """Classify using rule-based approach"""
        text_lower = text.lower()
        scores = {}
        matched_keywords = {}
        
        for doc_type, keywords in self.keywords.items():
            score = 0
            matches = []
            
            for keyword in keywords:
                if keyword.lower() in text_lower:
                    score += 1
                    matches.append(keyword)
            
            scores[doc_type] = score
            matched_keywords[doc_type] = matches
        
        # Find the best match
        best_type = max(scores, key=scores.get)
        best_score = scores[best_type]
        
        # Calculate confidence based on keyword matches
        if best_score == 0:
            return "Unknown", 0.0, {
                "method": "rule-based",
                "reason": "No matching keywords found",
                "all_scores": scores
            }
        
        max_possible_matches = max(len(keywords) for keywords in self.keywords.values())
        confidence = min(best_score / max_possible_matches, 1.0)
        
        return best_type, confidence, {
            "method": "rule-based",
            "matched_keywords": matched_keywords[best_type],
            "all_scores": scores
        }
    
    def _get_matched_keywords(self, text: str, doc_type: str) -> list:
        """Get keywords that matched for a specific document type"""
        text_lower = text.lower()
        keywords = self.keywords.get(doc_type, [])
        return [kw for kw in keywords if kw.lower() in text_lower]

class DocumentClassifierML(HybridDocumentClassifier):
    """Alias for hybrid classifier with ML enabled by default"""
    def __init__(self):
        super().__init__(use_ml=True)

class DocumentClassifierRule(HybridDocumentClassifier):
    """Alias for hybrid classifier with ML disabled (rule-based only)"""
    def __init__(self):
        super().__init__(use_ml=False)
