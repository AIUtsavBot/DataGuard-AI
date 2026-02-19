import pytest
import pandas as pd
import numpy as np
from app.agents.drift_detector import DriftDetectorAgent, SPCMonitor, DistributionDriftDetector

def test_spc_monitor_no_violation():
    """Test SPC monitor with normal data."""
    baseline = pd.Series([10, 12, 11, 13, 12] * 10)
    monitor = SPCMonitor(baseline)
    
    new_data = pd.Series([11, 12, 13])
    alerts = monitor.check_drift(new_data)
    
    assert len(alerts) == 0

def test_spc_monitor_violation():
    """Test SPC monitor detecting outliers."""
    baseline = pd.Series([10, 12, 11, 13, 12] * 10)
    monitor = SPCMonitor(baseline)
    
    # 50 is way beyond 3 sigma
    new_data = pd.Series([11, 50, 13])
    alerts = monitor.check_drift(new_data)
    
    assert len(alerts) == 1
    assert alerts[0].drift_type == 'spc_violation'
    assert alerts[0].severity == 'critical'

def test_distribution_drift_numeric():
    """Test detection of distribution shift in numeric data."""
    # Baseline: Normal distribution centered at 0
    baseline = pd.Series(np.random.normal(0, 1, 1000))
    
    # Current: Normal distribution centered at 5 (significant shift)
    current = pd.Series(np.random.normal(5, 1, 1000))
    
    detector = DistributionDriftDetector(baseline)
    alert = detector.detect_drift(current)
    
    assert alert is not None
    assert alert.drift_type == 'distribution_shift'

def test_drift_detector_agent_integration(clean_df):
    """Test complete drift detector agent."""
    # Start with a baseline
    baseline = clean_df.copy()
    
    # Create new data with drift
    current = clean_df.copy()
    current['age'] = current['age'] + 50  # Shift age distribution
    current.loc[0, 'salary'] = 1000000.0  # Anomaly
    
    agent = DriftDetectorAgent(baseline_data=baseline)
    results = agent.detect_drift(current)
    
    assert results['drift_detected'] is True
    assert results['total_alerts'] > 0
    
    # Should detect SPC violation for salary (anomaly) and distribution shift for age
    drift_types = [a['drift_type'] for a in results['alerts']]
    columns = [a['column'] for a in results['alerts']]
    
    assert 'spc_violation' in drift_types or 'anomaly' in drift_types
    assert 'age' in columns or 'salary' in columns
