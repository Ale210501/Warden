"""server.ai.anomaly_detector

Real-time anomaly detection using Random Forest model.
Reads network packets and generates alerts for malicious traffic.
"""

import os
import json
import pickle
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging
from pathlib import Path

# Import from shared package
import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from shared.models import Alert, Severity

class AnomalyDetector:
    """Real-time anomaly detector using Random Forest model"""
    
    # Service mapping
    SERVICE_MAP = {
        'http': 'http',
        'https': 'ssl',
        'ssh': 'ssh',
        'dns': 'dns',
        'smtp': 'smtp',
        'ftp': 'ftp',
        'telnet': 'telnet',
        'smb': 'smb',
        'unknown': '-'
    }
    
    def __init__(self, model_path: Optional[str] = None, alert_log_path: Optional[str] = None):
        """
        Initialize anomaly detector
        
        Args:
            model_path: Path to the trained model file (default: random_forest_best_model.pkl in ai/)
            alert_log_path: Path to alert log file (default: alert_log.json in data/)
        """
        # Setup logging first
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
        
        # Setup paths
        self.base_dir = Path(__file__).parent.parent.parent
        
        if model_path is None:
            self.model_path = self.base_dir / 'data' / 'models' / 'random_forest_best_model.pkl'
        else:
            self.model_path = Path(model_path)
            
        if alert_log_path is None:
            self.alert_log_path = self.base_dir / 'data' / 'alert_log.json'
        else:
            self.alert_log_path = Path(alert_log_path)
        
        # Load model and encoders
        self.model = self._load_model()
        self.feature_encoders = self._load_feature_encoders()
        self.feature_columns = self._load_feature_names()
        
        self.logger.info(f"Loaded {len(self.feature_columns)} features from training")
        self.logger.info(f"Loaded {len(self.feature_encoders)} categorical encoders")
        
    def _load_model(self):
        """Load the trained Random Forest model"""
        try:
            import joblib
            # Try joblib first (recommended for sklearn models)
            try:
                model = joblib.load(self.model_path)
                self.logger.info(f"Model loaded successfully from {self.model_path} using joblib")
                return model
            except:
                # Fallback to standard pickle
                with open(self.model_path, 'rb') as f:
                    model = pickle.load(f)
                self.logger.info(f"Model loaded successfully from {self.model_path} using pickle")
                return model
        except Exception as e:
            self.logger.error(f"Error loading model: {e}")
            self.logger.error("Try re-training and saving with joblib.dump() instead of pickle")
            raise
    
    def _load_feature_encoders(self):
        """Load feature encoders used during training"""
        try:
            import joblib
            encoder_path = self.model_path.parent / 'feature_encoders.pkl'
            encoders = joblib.load(encoder_path)
            self.logger.info(f"Feature encoders loaded from {encoder_path}")
            return encoders
        except Exception as e:
            self.logger.warning(f"Could not load feature encoders: {e}")
            self.logger.warning("Using default encoding - this may affect model performance")
            return {}
    
    def _load_feature_names(self):
        """Load feature names used during training"""
        try:
            import joblib
            features_path = self.model_path.parent / 'feature_names.pkl'
            feature_names = joblib.load(features_path)
            self.logger.info(f"Feature names loaded from {features_path}")
            return feature_names
        except Exception as e:
            self.logger.warning(f"Could not load feature names: {e}")
            # Fallback to default feature names
            return [
                'id.orig_p', 'id.resp_p', 'proto', 'service', 'duration',
                'orig_bytes', 'resp_bytes', 'conn_state', 'local_orig',
                'local_resp', 'missed_bytes', 'history', 'orig_pkts',
                'orig_ip_bytes', 'resp_pkts', 'resp_ip_bytes'
            ]
    
    def _preprocess_packet(self, packet_dict: Dict[str, Any]) -> pd.DataFrame:
        """
        Preprocess packet data for model prediction using same transformations as training
        
        Args:
            packet_dict: Dictionary containing packet information
            
        Returns:
            DataFrame with preprocessed features matching training distribution
        """
        # Create a copy to avoid modifying original
        data = packet_dict.copy()
        
        # Map service names
        if 'service' in data:
            data['service'] = self.SERVICE_MAP.get(data['service'], '-')
        
        # Build feature dictionary with all required columns
        features = {}
        for col in self.feature_columns:
            # Try both formats: 'id.orig_p' and 'id_orig_p'
            key = col.replace('.', '_')
            
            if key in data:
                features[col] = data[key]
            elif col in data:
                features[col] = data[col]
            else:
                # Set default values matching training preprocessing (fillna(0))
                features[col] = 0
        
        # Create DataFrame
        df = pd.DataFrame([features])
        
        # Apply fillna(0) like in training
        df = df.fillna(0)
        
        # Apply label encoding to categorical columns using training encoders
        for col in self.feature_encoders:
            if col in df.columns:
                le = self.feature_encoders[col]
                try:
                    # Convert to string and encode
                    df[col] = le.transform(df[col].astype(str))
                except ValueError as e:
                    # Handle unknown categories - use most frequent class or 0
                    self.logger.warning(f"Unknown value in {col}: {df[col].values[0]}. Using default encoding.")
                    df[col] = 0
        
        # Ensure column order matches training
        df = df[self.feature_columns]
        
        return df
    
    def detect(self, packet_dict: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Detect if a packet is anomalous
        
        Args:
            packet_dict: Dictionary containing packet information
            
        Returns:
            Alert dictionary if anomaly detected, None otherwise
        """
        try:
            # Preprocess packet
            features = self._preprocess_packet(packet_dict)
            
            # Make prediction
            prediction = self.model.predict(features)[0]
            
            # Get prediction probability if available
            if hasattr(self.model, 'predict_proba'):
                proba = self.model.predict_proba(features)[0]
                confidence = float(max(proba))
            else:
                confidence = 1.0
            
            # If anomaly detected (assuming 1 = malicious, 0 = benign)
            if prediction == 1:
                alert = self._create_alert(packet_dict, confidence)
                self._save_alert(alert)
                return alert
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error during detection: {e}")
            return None
    
    def _create_alert(self, packet_dict: Dict[str, Any], confidence: float) -> Dict[str, Any]:
        """
        Create alert dictionary
        
        Args:
            packet_dict: Original packet information
            confidence: Model confidence score
            
        Returns:
            Alert dictionary
        """
        # Determine severity based on confidence
        if confidence >= 0.9:
            severity = Severity.CRITICAL.value
        elif confidence >= 0.75:
            severity = Severity.HIGH.value
        elif confidence >= 0.5:
            severity = Severity.MEDIUM.value
        else:
            severity = Severity.LOW.value
        
        alert = {
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'packet_timestamp': packet_dict.get('ts', ''),
            'alert_type': 'malicious_traffic',
            'severity': severity,
            'confidence': round(confidence, 3),
            'source_ip': packet_dict.get('id_orig_h', 'unknown'),
            'source_port': packet_dict.get('id_orig_p', 0),
            'destination_ip': packet_dict.get('id_resp_h', 'unknown'),
            'destination_port': packet_dict.get('id_resp_p', 0),
            'protocol': packet_dict.get('proto', 'unknown'),
            'service': packet_dict.get('service', 'unknown'),
            'conn_state': packet_dict.get('conn_state', 'unknown'),
            'bytes_sent': packet_dict.get('orig_bytes', 0),
            'bytes_received': packet_dict.get('resp_bytes', 0),
            'description': (f"Malicious {packet_dict.get('proto', 'unknown').upper()} traffic detected "
                          f"from {packet_dict.get('id_orig_h', 'unknown')} "
                          f"to {packet_dict.get('id_resp_h', 'unknown')}")
        }
        
        return alert
    
    def _save_alert(self, alert: Dict[str, Any]) -> None:
        """
        Save alert to JSON log file
        
        Args:
            alert: Alert dictionary to save
        """
        try:
            # Ensure directory exists
            self.alert_log_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Load existing alerts
            if self.alert_log_path.exists():
                with open(self.alert_log_path, 'r') as f:
                    alerts = json.load(f)
            else:
                alerts = []
            
            # Append new alert
            alerts.append(alert)
            
            # Save back to file
            with open(self.alert_log_path, 'w') as f:
                json.dump(alerts, f, indent=2)
            
            self.logger.info(f"Alert saved: {alert['severity']} - {alert['description']}")
            
        except Exception as e:
            self.logger.error(f"Error saving alert: {e}")
    
    def detect_from_csv(self, csv_path: str, skip_rows: int = 0) -> List[Dict[str, Any]]:
        """
        Detect anomalies from CSV file
        
        Args:
            csv_path: Path to CSV file
            skip_rows: Number of rows to skip (to avoid reprocessing)
            
        Returns:
            List of alerts generated
        """
        try:
            # Read CSV
            df = pd.read_csv(csv_path)
            
            # Skip already processed rows
            if skip_rows > 0:
                df = df.iloc[skip_rows:]
            
            alerts = []
            
            # Process each row
            for idx, row in df.iterrows():
                packet_dict = row.to_dict()
                alert = self.detect(packet_dict)
                if alert:
                    alerts.append(alert)
            
            return alerts
            
        except Exception as e:
            self.logger.error(f"Error processing CSV: {e}")
            return []
    
    def monitor_realtime(self, traffic_log_path: Optional[str] = None, 
                        check_interval: int = 5) -> None:
        """
        Monitor traffic log in real-time for anomalies
        
        Args:
            traffic_log_path: Path to traffic log CSV file
            check_interval: Interval in seconds to check for new packets
        """
        import time
        
        if traffic_log_path is None:
            traffic_log_path = self.base_dir / 'data' / 'traffic_log.csv'
        else:
            traffic_log_path = Path(traffic_log_path)
        
        self.logger.info(f"Starting real-time monitoring of {traffic_log_path}")
        self.logger.info(f"Alerts will be saved to {self.alert_log_path}")
        
        last_processed_line = 0
        
        try:
            while True:
                if traffic_log_path.exists():
                    try:
                        # Read CSV
                        df = pd.read_csv(traffic_log_path)
                        current_lines = len(df)
                        
                        # Process new lines
                        if current_lines > last_processed_line:
                            new_packets = df.iloc[last_processed_line:]
                            
                            for idx, row in new_packets.iterrows():
                                packet_dict = row.to_dict()
                                self.detect(packet_dict)
                            
                            self.logger.info(f"Processed {len(new_packets)} new packets")
                            last_processed_line = current_lines
                        
                    except Exception as e:
                        self.logger.error(f"Error reading traffic log: {e}")
                
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            self.logger.info("Stopping real-time monitoring")


def detect_anomalies(stream):
    """Legacy function for compatibility.
    
    Args:
        stream: iterable of packet dicts
    
    Returns:
        list: list of alerts
    """
    detector = AnomalyDetector()
    alerts = []
    
    for packet in stream:
        alert = detector.detect(packet)
        if alert:
            alerts.append(alert)
    
    return alerts


if __name__ == "__main__":
    # Example usage
    detector = AnomalyDetector()
    
    # Monitor traffic log in real-time
    detector.monitor_realtime(check_interval=2)
