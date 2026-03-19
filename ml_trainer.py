"""
Machine Learning Model Trainer for Document Classification
Trains classifier on diverse document formats using sklearn
"""
import json
import pickle
from pathlib import Path
from typing import Tuple, List, Dict
import logging

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

logger = logging.getLogger(__name__)

class DocumentClassifierTrainer:
    """Train ML-based document classifier on diverse document formats"""
    
    def __init__(self):
        self.model_dir = Path(__file__).parent / "models"
        self.model_dir.mkdir(exist_ok=True)
        self.dataset_path = Path(__file__).parent / "training_data" / "ml_training_data.json"
        
        # Define the ML pipeline
        self.pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(
                max_features=500,
                stop_words='english',
                ngram_range=(1, 2),
                min_df=1,
                max_df=0.95
            )),
            ('classifier', RandomForestClassifier(
                n_estimators=100,
                max_depth=20,
                random_state=42,
                n_jobs=-1
            ))
        ])
        
        self.label_encoder = {}
        self.label_decoder = {}
        self.X_train = None
        self.y_train = None
        self.X_test = None
        self.y_test = None
    
    def load_training_data(self) -> Tuple[List[str], List[str]]:
        """Load training data from JSON file"""
        print(f"Loading training data from {self.dataset_path}...")
        
        if not self.dataset_path.exists():
            raise FileNotFoundError(f"Dataset not found at {self.dataset_path}")
        
        with open(self.dataset_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        texts = [sample['text'] for sample in data]
        labels = [sample['doc_type'] for sample in data]
        
        print(f"✓ Loaded {len(texts)} samples")
        print(f"  Document types: {set(labels)}")
        
        return texts, labels
    
    def prepare_data(self, texts: List[str], labels: List[str], test_size: float = 0.2):
        """Prepare and split training data"""
        print(f"\nPreparing training data...")
        
        # Encode labels
        unique_labels = list(set(labels))
        self.label_encoder = {label: idx for idx, label in enumerate(unique_labels)}
        self.label_decoder = {idx: label for label, idx in self.label_encoder.items()}
        
        encoded_labels = [self.label_encoder[label] for label in labels]
        
        # For small datasets, use 0.3 test size or no split if < 10 samples
        total_samples = len(texts)
        if total_samples < 10:
            # Use all for training, validation will be done during training
            self.X_train = texts
            self.X_test = texts[-1:]  # Keep at least one for test
            self.y_train = encoded_labels
            self.y_test = [encoded_labels[-1]]
            print(f"⚠ Small dataset detected ({total_samples} samples)")
            print(f"  Using all for training, minimal test set")
        else:
            # Adjust test size based on number of classes
            min_test_size = max(len(unique_labels), int(total_samples * 0.2))
            actual_test_size = min(test_size, (total_samples - len(unique_labels)) / total_samples)
            actual_test_size = max(actual_test_size, len(unique_labels) / total_samples)
            
            self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
                texts, encoded_labels, test_size=actual_test_size, random_state=42, stratify=encoded_labels
            )
        
        print(f"✓ Data prepared:")
        print(f"  Training samples: {len(self.X_train)}")
        print(f"  Test samples: {len(self.X_test)}")
        print(f"  Classes: {list(self.label_decoder.values())}")
    
    def train(self):
        """Train the classifier"""
        print(f"\nTraining classifier...")
        
        self.pipeline.fit(self.X_train, self.y_train)
        
        print("✓ Training complete")
        self.evaluate()
    
    def evaluate(self):
        """Evaluate model performance"""
        print(f"\nEvaluating model...")
        
        # Training accuracy
        train_pred = self.pipeline.predict(self.X_train)
        train_acc = accuracy_score(self.y_train, train_pred)
        
        # Test accuracy
        test_pred = self.pipeline.predict(self.X_test)
        test_acc = accuracy_score(self.y_test, test_pred)
        
        print(f"\nAccuracy Scores:")
        print(f"  Training Accuracy: {train_acc:.2%}")
        print(f"  Test Accuracy: {test_acc:.2%}")
        
        # Detailed classification report
        print(f"\nDetailed Classification Report:")
        print("-" * 60)
        report = classification_report(
            self.y_test, test_pred,
            target_names=[self.label_decoder[i] for i in range(len(self.label_decoder))]
        )
        print(report)
        
        # Confusion matrix
        print(f"\nConfusion Matrix:")
        cm = confusion_matrix(self.y_test, test_pred)
        labels = [self.label_decoder[i] for i in range(len(self.label_decoder))]
        
        # Print formatted confusion matrix
        max_label_len = max(len(l) for l in labels)
        print(f"{'':>{max_label_len}} " + " ".join(f"{l:>8}" for l in labels))
        for i, label in enumerate(labels):
            row = " ".join(f"{cm[i,j]:>8}" for j in range(len(labels)))
            print(f"{label:>{max_label_len}} {row}")
    
    def save_model(self):
        """Save trained model"""
        model_file = self.model_dir / "document_classifier_model.pkl"
        encoder_file = self.model_dir / "label_encoder.pkl"
        decoder_file = self.model_dir / "label_decoder.pkl"
        
        with open(model_file, 'wb') as f:
            pickle.dump(self.pipeline, f)
        
        with open(encoder_file, 'wb') as f:
            pickle.dump(self.label_encoder, f)
        
        with open(decoder_file, 'wb') as f:
            pickle.dump(self.label_decoder, f)
        
        print(f"\n✓ Model saved:")
        print(f"  Model: {model_file}")
        print(f"  Label Encoder: {encoder_file}")
        print(f"  Label Decoder: {decoder_file}")
    
    def predict(self, text: str) -> Tuple[str, float]:
        """Make prediction on new text"""
        probabilities = self.pipeline.predict_proba([text])[0]
        predicted_class = self.pipeline.predict([text])[0]
        confidence = probabilities[predicted_class]
        
        return self.label_decoder[predicted_class], confidence
    
    def get_feature_importance(self, top_n: int = 10):
        """Get top feature importances"""
        classifier = self.pipeline.named_steps['classifier']
        vectorizer = self.pipeline.named_steps['tfidf']
        
        feature_names = vectorizer.get_feature_names_out()
        importances = classifier.feature_importances_
        
        # Get top features
        top_indices = np.argsort(importances)[-top_n:][::-1]
        
        print(f"\nTop {top_n} Important Features:")
        for idx, feature_idx in enumerate(top_indices, 1):
            print(f"  {idx}. {feature_names[feature_idx]}: {importances[feature_idx]:.4f}")

def main():
    """Main training function"""
    print("="*70)
    print("DOCUMENT CLASSIFIER ML TRAINING")
    print("="*70)
    
    # Generate dataset
    from dataset_generator import DocumentDataset
    generator = DocumentDataset()
    generator.save_dataset()
    
    # Train model
    trainer = DocumentClassifierTrainer()
    texts, labels = trainer.load_training_data()
    trainer.prepare_data(texts, labels)
    trainer.train()
    trainer.save_model()
    trainer.get_feature_importance()
    
    # Test predictions
    print("\n" + "="*70)
    print("TESTING PREDICTIONS")
    print("="*70)
    
    test_samples = [
        "INVOICE Number 12345 dated 15-Jan-2024 for purchase of goods",
        "ELECTRICITY BILL for consumption of 500 units",
        "PAYMENT RECEIPT for amount 50000 received",
        "GST INVOICE with GSTIN 12345670"
    ]
    
    for sample in test_samples:
        doc_type, confidence = trainer.predict(sample)
        print(f"\nText: {sample[:50]}...")
        print(f"Predicted: {doc_type} (Confidence: {confidence:.2%})")

if __name__ == "__main__":
    main()
