import pytest
import pandas as pd
from unittest.mock import MagicMock
from app.services.validation_orchestrator import run_validation
from app.models import ValidationRun

def test_validation_orchestrator_integration(app, clean_df, baseline_schema, monkeypatch):
    """Test full validation pipeline."""
    
    # Mock load_dataset to avoid file I/O
    monkeypatch.setattr('app.services.validation_orchestrator.load_dataset', lambda x: clean_df)
    
    # Mock ValidationRun
    run = ValidationRun(
        id='123',
        original_file_path='test.csv',
        status='running'
    )
    
    # Config
    config = {
        'domain': 'test',
        'quality_weights': {}
    }
    
    # Mock LLM and other external dependencies if needed
    # (Agents are instantiated inside run_validation, so we rely on their logic or mock classes)
    # For integration test, we use real agents (except LLM)
    
    with app.app_context():
        results = run_validation(run, baseline_path=None, config=config)
        
        assert results['overall_passed'] is True
        assert 'schema' in results
        assert 'quality' in results
        assert 'semantic' in results
