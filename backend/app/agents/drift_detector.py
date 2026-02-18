"""Drift Detector Agent - Statistical drift and anomaly detection."""
from typing import Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.ensemble import IsolationForest


@dataclass
class DriftAlert:
    """Alert for detected drift."""
    column: str
    drift_type: str  # 'spc_violation', 'distribution_shift', 'anomaly'
    severity: str  # 'low', 'medium', 'high', 'critical'
    timestamp: datetime
    details: Dict
    recommended_action: str


class SPCMonitor:
    """Statistical Process Control for continuous monitoring."""
    
    def __init__(self, baseline_data: pd.Series, sigma_threshold: float = 3.0):
        """Initialize SPC monitor.
        
        Args:
            baseline_data: Baseline data series
            sigma_threshold: Number of standard deviations for control limits
        """
        self.mean = baseline_data.mean()
        self.std = baseline_data.std()
        self.ucl = self.mean + sigma_threshold * self.std  # Upper control limit
        self.lcl = self.mean - sigma_threshold * self.std  # Lower control limit
        self.sigma_threshold = sigma_threshold
    
    def check_drift(self, new_data: pd.Series) -> List[DriftAlert]:
        """Check if new data violates control limits.
        
        Args:
            new_data: New data to check
            
        Returns:
            List of drift alerts
        """
        alerts = []
        
        # Find violations
        violations = new_data[(new_data > self.ucl) | (new_data < self.lcl)]
        
        for idx, value in violations.items():
            sigma_distance = abs(value - self.mean) / self.std if self.std > 0 else 0
            
            severity = 'critical' if sigma_distance > 5 \
                      else 'high' if sigma_distance > 4 \
                      else 'medium'
            
            alerts.append(DriftAlert(
                column=new_data.name if hasattr(new_data, 'name') else 'unknown',
                drift_type='spc_violation',
                severity=severity,
                timestamp=datetime.now(),
                details={
                    'value': float(value),
                    'expected_range': (float(self.lcl), float(self.ucl)),
                    'sigma_distance': float(sigma_distance),
                    'index': str(idx)
                },
                recommended_action='Investigate outlier' if sigma_distance > 4 else 'Monitor pattern'
            ))
        
        return alerts


class DistributionDriftDetector:
    """Detects shifts in data distribution."""
    
    def __init__(self, baseline_data: pd.Series, p_value_threshold: float = 0.05):
        """Initialize distribution drift detector.
        
        Args:
            baseline_data: Baseline data
            p_value_threshold: P-value threshold for significance
        """
        self.baseline = baseline_data
        self.p_value_threshold = p_value_threshold
        self.is_continuous = pd.api.types.is_numeric_dtype(baseline_data)
    
    def detect_drift(self, current_data: pd.Series) -> Optional[DriftAlert]:
        """Run statistical test for distribution drift.
        
        Args:
            current_data: Current data to test
            
        Returns:
            DriftAlert if drift detected, None otherwise
        """
        if self.is_continuous:
            # Kolmogorov-Smirnov test for continuous data
            statistic, p_value = stats.ks_2samp(self.baseline, current_data)
            test_name = "Kolmogorov-Smirnov"
        else:
            # Chi-square test for categorical data
            baseline_counts = self.baseline.value_counts()
            current_counts = current_data.value_counts()
            
            # Align categories
            all_categories = set(baseline_counts.index) | set(current_counts.index)
            baseline_freq = [baseline_counts.get(cat, 0) for cat in all_categories]
            current_freq = [current_counts.get(cat, 0) for cat in all_categories]
            
            # Avoid division by zero
            baseline_freq = [max(f, 1) for f in baseline_freq]
            
            statistic, p_value = stats.chisquare(current_freq, baseline_freq)
            test_name = "Chi-square"
        
        drift_detected = p_value < self.p_value_threshold
        
        if drift_detected:
            severity = 'high' if p_value < 0.01 else 'medium'
            
            return DriftAlert(
                column=current_data.name if hasattr(current_data, 'name') else 'unknown',
                drift_type='distribution_shift',
                severity=severity,
                timestamp=datetime.now(),
                details={
                    'test': test_name,
                    'statistic': float(statistic),
                    'p_value': float(p_value),
                    'baseline_mean': float(self.baseline.mean()) if self.is_continuous else None,
                    'current_mean': float(current_data.mean()) if self.is_continuous else None
                },
                recommended_action='Review data source for changes'
            )
        
        return None


class AnomalyDetector:
    """ML-based anomaly detection using Isolation Forest."""
    
    def __init__(self, contamination: float = 0.1):
        """Initialize anomaly detector.
        
        Args:
            contamination: Expected proportion of outliers
        """
        self.model = IsolationForest(
            contamination=contamination,
            random_state=42,
            n_estimators=100,
            max_samples='auto'
        )
        self.is_fitted = False
        self.threshold = None
    
    def fit(self, baseline_data: pd.DataFrame):
        """Train on baseline data.
        
        Args:
            baseline_data: Clean baseline data
        """
        self.model.fit(baseline_data)
        self.is_fitted = True
        
        # Calculate score threshold
        scores = self.model.decision_function(baseline_data)
        self.threshold = np.percentile(scores, 5)  # 5th percentile
    
    def detect_anomalies(self, new_data: pd.DataFrame) -> List[DriftAlert]:
        """Detect anomalies in new data.
        
        Args:
            new_data: Data to check for anomalies
            
        Returns:
            List of anomaly alerts
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted first")
        
        predictions = self.model.predict(new_data)
        scores = self.model.decision_function(new_data)
        
        alerts = []
        anomaly_indices = np.where(predictions == -1)[0]
        
        for idx in anomaly_indices:
            score = scores[idx]
            severity = 'high' if score < self.threshold * 0.5 else 'medium'
            
            alerts.append(DriftAlert(
                column='multivariate',
                drift_type='anomaly',
                severity=severity,
                timestamp=datetime.now(),
                details={
                    'anomaly_score': float(score),
                    'threshold': float(self.threshold),
                    'record_index': int(idx),
                    'record_data': new_data.iloc[idx].to_dict()
                },
                recommended_action='Investigate record for data quality issues'
            ))
        
        return alerts


class DriftDetectorAgent:
    """Complete drift detection agent."""
    
    def __init__(self, baseline_data: pd.DataFrame, config: Optional[Dict] = None):
        """Initialize Drift Detector Agent.
        
        Args:
            baseline_data: Baseline dataset for comparison
            config: Configuration parameters
        """
        self.baseline = baseline_data
        self.config = config or {}
        self.spc_monitors = {}
        self.distribution_detectors = {}
        self.anomaly_detector = AnomalyDetector(
            contamination=self.config.get('anomaly_contamination', 0.1)
        )
        
        self._initialize_detectors()
    
    def _initialize_detectors(self):
        """Initialize appropriate detector for each column."""
        # Per-column detectors
        for column in self.baseline.columns:
            if pd.api.types.is_numeric_dtype(self.baseline[column]):
                sigma_threshold = self.config.get('spc_sigma_threshold', 3.0)
                self.spc_monitors[column] = SPCMonitor(
                    self.baseline[column],
                    sigma_threshold=sigma_threshold
                )
            
            p_value_threshold = self.config.get('drift_p_value_threshold', 0.05)
            self.distribution_detectors[column] = DistributionDriftDetector(
                self.baseline[column],
                p_value_threshold=p_value_threshold
            )
        
        # Multivariate anomaly detection
        numeric_cols = self.baseline.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            self.anomaly_detector.fit(self.baseline[numeric_cols])
    
    def detect_drift(self, current_data: pd.DataFrame) -> Dict:
        """Comprehensive drift detection.
        
        Args:
            current_data: Current dataset to analyze
            
        Returns:
            Dictionary with drift detection results and alerts
        """
        all_alerts = []
        
        # Per-column drift detection
        for column in current_data.columns:
            if column not in self.baseline.columns:
                continue
            
            # SPC for numeric columns
            if column in self.spc_monitors:
                spc_alerts = self.spc_monitors[column].check_drift(current_data[column])
                all_alerts.extend(spc_alerts)
            
            # Distribution drift
            if column in self.distribution_detectors:
                drift_alert = self.distribution_detectors[column].detect_drift(
                    current_data[column]
                )
                if drift_alert:
                    all_alerts.append(drift_alert)
        
        # Multivariate anomaly detection
        numeric_cols = current_data.select_dtypes(include=[np.number]).columns
        shared_numeric_cols = [c for c in numeric_cols if c in self.baseline.columns]
        
        if shared_numeric_cols and self.anomaly_detector.is_fitted:
            anomaly_alerts = self.anomaly_detector.detect_anomalies(
                current_data[shared_numeric_cols]
            )
            all_alerts.extend(anomaly_alerts)
        
        # Summarize results
        return {
            'drift_detected': len(all_alerts) > 0,
            'total_alerts': len(all_alerts),
            'alerts_by_severity': {
                'critical': len([a for a in all_alerts if a.severity == 'critical']),
                'high': len([a for a in all_alerts if a.severity == 'high']),
                'medium': len([a for a in all_alerts if a.severity == 'medium']),
                'low': len([a for a in all_alerts if a.severity == 'low'])
            },
            'alerts': [self._alert_to_dict(alert) for alert in all_alerts],
            'timestamp': datetime.now().isoformat()
        }
    
    def _alert_to_dict(self, alert: DriftAlert) -> Dict:
        """Convert DriftAlert to dictionary.
        
        Args:
            alert: DriftAlert object
            
        Returns:
            Dictionary representation
        """
        return {
            'column': alert.column,
            'drift_type': alert.drift_type,
            'severity': alert.severity,
            'timestamp': alert.timestamp.isoformat(),
            'details': alert.details,
            'recommended_action': alert.recommended_action
        }
