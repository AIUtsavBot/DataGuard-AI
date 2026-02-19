import pytest
import pandas as pd
from unittest.mock import MagicMock
from app.agents.semantic_validator import SemanticValidatorAgent

def test_semantic_rule_outlier(clean_df):
    """Test rule-based outlier detection."""
    # Schema with mean/std
    schema = {
        'columns': {
            'age': {'dtype': 'int64', 'mean': 30, 'std': 5}
        }
    }
    
    # Age 100 is (100-30)/5 = 14 sigma -> extreme outlier
    record = {'id': 1, 'age': 100}
    
    agent = SemanticValidatorAgent(use_llm=False)
    result = agent.validate_record(record, schema, [], {})
    
    assert result.is_valid is False
    assert any(i.issue_type == 'extreme_outlier' for i in result.issues)

def test_semantic_rule_placeholder(clean_df):
    """Test detection of placeholder values."""
    record = {'id': 1, 'name': 'N/A'}
    
    agent = SemanticValidatorAgent(use_llm=False)
    result = agent.validate_record(record, {}, [], {})
    
    assert result.is_valid is True  # Medium severity doesn't make record invalid by default
    assert any(i.issue_type == 'placeholder_value' for i in result.issues)

def test_semantic_llm_mock(clean_df):
    """Test LLM-based validation with mocked response."""
    agent = SemanticValidatorAgent(use_llm=True, api_key="sk-fake-key")
    
    # Mock the LLM
    agent.llm = MagicMock()
    # Mock prompt template
    agent.prompt_template = MagicMock()
    agent.prompt_template.format.return_value = "Mock Prompt"
    
    agent.llm_enabled = True  # Force enable to bypass import errors in environment
    agent.llm.predict.return_value = '''
    {
        "record_id": "1",
        "is_valid": false,
        "overall_confidence": 0.9,
        "issues": [
            {
                "field": "email",
                "severity": "high",
                "issue_type": "semantic",
                "explanation": "Invalid email format",
                "confidence": 0.9,
                "suggested_action": "Fix email"
            }
        ],
        "reasoning": "Test reasoning"
    }
    '''
    
    record = {'id': 1, 'email': 'bad-email'}
    result = agent.validate_record(record, {}, [], {})
    
    assert result.is_valid is False
    assert len(result.issues) == 1
    assert result.issues[0].field == 'email'
