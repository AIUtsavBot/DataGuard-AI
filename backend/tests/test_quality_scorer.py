import pytest
import pandas as pd
import numpy as np
from app.agents.quality_scorer import QualityScorerAgent

def test_quality_completeness(clean_df):
    """Test completeness score."""
    agent = QualityScorerAgent()
    
    # Perfect completeness
    dim = agent.calculate_completeness(clean_df)
    assert dim.score == 100.0
    
    # Missing values
    dirty = clean_df.copy()
    dirty.loc[0, 'age'] = None  # 1 missing out of 25 cells (5x5)
    
    dim = agent.calculate_completeness(dirty)
    expected = (24/25) * 100
    assert dim.score == expected

def test_quality_validity(clean_df, baseline_schema):
    """Test validity score."""
    agent = QualityScorerAgent()
    
    # Perfect validity
    dim = agent.calculate_validity(clean_df, baseline_schema)
    assert dim.score == 100.0
    
    # Invalid type
    dirty = clean_df.copy()
    dirty.loc[0, 'age'] = 'invalid'  # 1 invalid out of 5 values in 'age' col
    
    # Note: Validity implementation checks all columns in schema.
    # If 5 cols * 5 rows = 25 values.
    # 1 invalid value -> 24/25 * 100
    dim = agent.calculate_validity(dirty, baseline_schema)
    assert dim.score < 100.0

def test_overall_quality_score(clean_df, baseline_schema):
    """Test overall weighted score."""
    agent = QualityScorerAgent()
    results = agent.calculate_overall_quality(clean_df, baseline_schema)
    
    assert results['overall_score'] > 90
    assert results['grade'] == 'Excellent'
