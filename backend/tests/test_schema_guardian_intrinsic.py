
import pytest
import pandas as pd
from app.agents.schema_guardian import SchemaGuardianAgent

def test_intrinsic_high_null_rate():
    """Test detection of high null rate columns."""
    df = pd.DataFrame({
        'id': range(10),
        'mostly_null': [None] * 9 + [1],  # 90% null
        'some_null': [None] * 3 + [1] * 7  # 30% null
    })
    
    agent = SchemaGuardianAgent()
    report = agent.validate_schema(df, baseline_schema=None)
    
    assert report.total_issues > 0
    
    issues = report.issues
    high_null = next((i for i in issues if i['column'] == 'mostly_null'), None)
    some_null = next((i for i in issues if i['column'] == 'some_null'), None)
    
    assert high_null is not None
    assert high_null['severity'] == 'high'
    
    assert some_null is not None
    assert some_null['severity'] == 'medium'

def test_intrinsic_constant_column():
    """Test detection of constant columns."""
    df = pd.DataFrame({
        'id': range(10),
        'constant': [5] * 10
    })
    
    agent = SchemaGuardianAgent()
    report = agent.validate_schema(df, baseline_schema=None)
    
    constant_issue = next((i for i in report.issues if i['column'] == 'constant'), None)
    
    assert constant_issue is not None
    assert constant_issue['type'] == 'constant_column'
    assert constant_issue['severity'] == 'low'

def test_intrinsic_duplicate_rows():
    """Test detection of duplicate rows."""
    df = pd.DataFrame({
        'col1': [1, 1, 2],
        'col2': ['a', 'a', 'b']
    })
    
    agent = SchemaGuardianAgent()
    report = agent.validate_schema(df, baseline_schema=None)
    
    dup_issue = next((i for i in report.issues if i['type'] == 'duplicate_rows'), None)
    
    assert dup_issue is not None
    assert dup_issue['severity'] == 'medium'
    assert dup_issue['details']['duplicate_count'] == 1
