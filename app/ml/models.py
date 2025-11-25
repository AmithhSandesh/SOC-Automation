import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
import joblib
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from app.config import settings
from app.logger import setup_logger

logger = setup_logger(__name__)


class AnomalyDetector:
    """Machine learning-based anomaly detection"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.model_path = Path(settings.ML_MODEL_PATH) / "anomaly_detector.joblib"
        self.scaler_path = Path(settings.ML_MODEL_PATH) / "anomaly_scaler.joblib"
        self._load_model()
    
    def _load_model(self):
        """Load trained model if exists"""
        try:
            if self.model_path.exists():
                self.model = joblib.load(self.model_path)
                self.scaler = joblib.load(self.scaler_path)
                logger.info("Loaded anomaly detection model")
            else:
                logger.info("No pre-trained anomaly model found")
        except Exception as e:
            logger.error(f"Error loading anomaly model: {str(e)}")
    
    def train(self, training_data: List[Dict], contamination: float = 0.1):
        """
        Train anomaly detection model
        
        Args:
            training_data: List of alert data dictionaries
            contamination: Expected proportion of anomalies
        """
        try:
            # Extract features
            X = self._extract_features(training_data)
            
            if len(X) < 10:
                logger.warning("Insufficient training data for anomaly detection")
                return
            
            # Scale features
            X_scaled = self.scaler.fit_transform(X)
            
            # Train Isolation Forest
            self.model = IsolationForest(
                contamination=contamination,
                random_state=42,
                n_estimators=100
            )
            self.model.fit(X_scaled)
            
            # Save model
            self.model_path.parent.mkdir(parents=True, exist_ok=True)
            joblib.dump(self.model, self.model_path)
            joblib.dump(self.scaler, self.scaler_path)
            
            logger.info(f"Trained anomaly detection model on {len(X)} samples")
        
        except Exception as e:
            logger.error(f"Error training anomaly model: {str(e)}")
    
    def predict(self, alert_data: Dict) -> Tuple[bool, float]:
        """
        Predict if an alert is anomalous
        
        Args:
            alert_data: Alert data dictionary
        
        Returns:
            Tuple of (is_anomaly, anomaly_score)
        """
        try:
            if self.model is None:
                return False, 0.0
            
            # Extract features
            X = self._extract_features([alert_data])
            X_scaled = self.scaler.transform(X)
            
            # Predict
            prediction = self.model.predict(X_scaled)[0]
            anomaly_score = self.model.score_samples(X_scaled)[0]
            
            # Convert score to 0-1 range (higher = more anomalous)
            normalized_score = 1 / (1 + np.exp(anomaly_score))
            
            is_anomaly = prediction == -1
            
            return is_anomaly, float(normalized_score)
        
        except Exception as e:
            logger.error(f"Error predicting anomaly: {str(e)}")
            return False, 0.0
    
    def _extract_features(self, data: List[Dict]) -> np.ndarray:
        """Extract numerical features from alert data"""
        features = []
        
        for alert in data:
            feature_vector = [
                self._encode_severity(alert.get("severity", "medium")),
                len(str(alert.get("description", ""))),
                alert.get("rule_level", 0),
                len(alert.get("tags", [])),
                self._time_of_day(alert.get("timestamp")),
                self._day_of_week(alert.get("timestamp"))
            ]
            features.append(feature_vector)
        
        return np.array(features)
    
    def _encode_severity(self, severity: str) -> int:
        """Encode severity as integer"""
        severity_map = {
            "low": 1,
            "medium": 2,
            "high": 3,
            "critical": 4
        }
        return severity_map.get(severity.lower(), 2)
    
    def _time_of_day(self, timestamp) -> int:
        """Extract hour of day from timestamp"""
        try:
            if isinstance(timestamp, str):
                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            else:
                dt = timestamp or datetime.utcnow()
            return dt.hour
        except:
            return 12
    
    def _day_of_week(self, timestamp) -> int:
        """Extract day of week from timestamp"""
        try:
            if isinstance(timestamp, str):
                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            else:
                dt = timestamp or datetime.utcnow()
            return dt.weekday()
        except:
            return 0


class AlertClassifier:
    """Machine learning-based alert classification"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.model_path = Path(settings.ML_MODEL_PATH) / "alert_classifier.joblib"
        self.scaler_path = Path(settings.ML_MODEL_PATH) / "classifier_scaler.joblib"
        self.encoder_path = Path(settings.ML_MODEL_PATH) / "label_encoder.joblib"
        self._load_model()
    
    def _load_model(self):
        """Load trained model if exists"""
        try:
            if self.model_path.exists():
                self.model = joblib.load(self.model_path)
                self.scaler = joblib.load(self.scaler_path)
                self.label_encoder = joblib.load(self.encoder_path)
                logger.info("Loaded alert classifier model")
            else:
                logger.info("No pre-trained classifier model found")
        except Exception as e:
            logger.error(f"Error loading classifier model: {str(e)}")
    
    def train(self, training_data: List[Dict], labels: List[str]):
        """
        Train alert classification model
        
        Args:
            training_data: List of alert data dictionaries
            labels: Corresponding classification labels
        """
        try:
            if len(training_data) < 20:
                logger.warning("Insufficient training data for classification")
                return
            
            # Extract features
            X = self._extract_features(training_data)
            y = self.label_encoder.fit_transform(labels)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )
            
            # Scale features
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Train Random Forest
            self.model = RandomForestClassifier(
                n_estimators=100,
                random_state=42,
                class_weight='balanced'
            )
            self.model.fit(X_train_scaled, y_train)
            
            # Evaluate
            y_pred = self.model.predict(X_test_scaled)
            accuracy = accuracy_score(y_test, y_pred)
            
            logger.info(f"Alert classifier accuracy: {accuracy:.2f}")
            logger.info(f"\n{classification_report(y_test, y_pred, target_names=self.label_encoder.classes_)}")
            
            # Save model
            self.model_path.parent.mkdir(parents=True, exist_ok=True)
            joblib.dump(self.model, self.model_path)
            joblib.dump(self.scaler, self.scaler_path)
            joblib.dump(self.label_encoder, self.encoder_path)
            
            logger.info(f"Trained alert classifier on {len(X)} samples")
        
        except Exception as e:
            logger.error(f"Error training classifier: {str(e)}")
    
    def predict(self, alert_data: Dict) -> Tuple[str, float]:
        """
        Classify an alert
        
        Args:
            alert_data: Alert data dictionary
        
        Returns:
            Tuple of (classification, confidence)
        """
        try:
            if self.model is None:
                return "unknown", 0.0
            
            # Extract features
            X = self._extract_features([alert_data])
            X_scaled = self.scaler.transform(X)
            
            # Predict
            prediction = self.model.predict(X_scaled)[0]
            probabilities = self.model.predict_proba(X_scaled)[0]
            
            classification = self.label_encoder.inverse_transform([prediction])[0]
            confidence = float(max(probabilities))
            
            return classification, confidence
        
        except Exception as e:
            logger.error(f"Error classifying alert: {str(e)}")
            return "unknown", 0.0
    
    def _extract_features(self, data: List[Dict]) -> np.ndarray:
        """Extract numerical features from alert data"""
        features = []
        
        for alert in data:
            feature_vector = [
                self._encode_severity(alert.get("severity", "medium")),
                len(str(alert.get("description", ""))),
                alert.get("rule_level", 0),
                len(alert.get("tags", [])),
                self._time_of_day(alert.get("timestamp")),
                self._day_of_week(alert.get("timestamp")),
                len(alert.get("source_ip", "")),
                len(alert.get("destination_ip", ""))
            ]
            features.append(feature_vector)
        
        return np.array(features)
    
    def _encode_severity(self, severity: str) -> int:
        """Encode severity as integer"""
        severity_map = {
            "low": 1,
            "medium": 2,
            "high": 3,
            "critical": 4
        }
        return severity_map.get(severity.lower(), 2)
    
    def _time_of_day(self, timestamp) -> int:
        """Extract hour of day from timestamp"""
        try:
            if isinstance(timestamp, str):
                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            else:
                dt = timestamp or datetime.utcnow()
            return dt.hour
        except:
            return 12
    
    def _day_of_week(self, timestamp) -> int:
        """Extract day of week from timestamp"""
        try:
            if isinstance(timestamp, str):
                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            else:
                dt = timestamp or datetime.utcnow()
            return dt.weekday()
        except:
            return 0


# Singleton instances
anomaly_detector = AnomalyDetector()
alert_classifier = AlertClassifier()
