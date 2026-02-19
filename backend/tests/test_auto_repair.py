import pytest
import pandas as pd
import numpy as np
from app.agents.auto_repair import AutoRepairAgent, PatternBasedRepair

def test_pattern_repair_email():
    """Test email repair patterns."""
    assert PatternBasedRepair.repair_email('user@gmail.co')[0] == 'user@gmail.com'
    assert PatternBasedRepair.repair_email('user@@yahoo.com')[0] == 'user@yahoo.com'
    repaired, conf = PatternBasedRepair.repair_email('valid@email.com')
    assert repaired == 'valid@email.com'  # Returns original for valid email

def test_pattern_repair_phone():
    """Test phone repair patterns."""
    # 1234567890 -> (123) 456-7890
    repaired, conf = PatternBasedRepair.repair_phone('1234567890')
    assert repaired == '(123) 456-7890'
    assert conf > 0.7

def test_ml_repair_imputation():
    """Test KNN imputation for missing values."""
    # Dataset with correlation between x and y
    data = {
        'x': [1.0, 2.0, 3.0, 4.0, 5.0],
        'y': [2.0, 4.0, 6.0, 8.0, 10.0]
    }
    df = pd.DataFrame(data)
    
    # Train on clean data
    agent = AutoRepairAgent(baseline_data=df)
    
    # Introduce missing value
    dirty = df.copy()
    dirty.loc[2, 'y'] = np.nan  # Should be 6.0
    
    results = agent.repair_dataset(dirty)
    repaired_df = results['repaired_data']
    
    # Check if imputed close to 6.0
    assert abs(repaired_df.loc[2, 'y'] - 6.0) < 0.5
    assert results['total_repairs'] == 1
