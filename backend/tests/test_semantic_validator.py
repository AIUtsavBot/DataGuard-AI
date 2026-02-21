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
    
    # Mock the response object
    mock_response = MagicMock()
    mock_response.content = '''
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
    agent.llm.invoke.return_value = mock_response
    
    record = {'id': 1, 'email': 'bad-email'}
    result = agent.validate_record(record, {}, [], {})
    
    assert result.is_valid is False
    assert len(result.issues) == 1
    assert result.issues[0].field == 'email'

def test_semantic_llm_fallback(clean_df):
    """Test fallback to rules when LLM fails."""
    agent = SemanticValidatorAgent(use_llm=True, api_key="sk-fake-key")
    agent.llm = MagicMock()
    # Mock invoke to raise exception
    agent.llm.invoke.side_effect = Exception("Quota exceeded")
    agent.llm_enabled = True
    
    # Record with a clear rule violation (extreme outlier)
    # Schema needs mean/std for rule to trigger
    schema = {
        'columns': {
            'age': {'dtype': 'int64', 'mean': 30, 'std': 5}
        }
    }
    record = {'id': 1, 'age': 100}
    
    result = agent.validate_record(record, schema, [], {})
    
    # Should fall back to rules and find the outlier
    assert result is not None
    assert agent.llm_enabled is False  # Should disable LLM
    assert result.is_valid is False
    assert any(i.issue_type == 'extreme_outlier' for i in result.issues)
