import pytest
import pandas as pd
from app.agents.schema_guardian import SchemaGuardianAgent

def test_infer_schema(clean_df):
    """Test schema inference from a clean DataFrame."""
    agent = SchemaGuardianAgent()
    schema = agent.infer_schema(clean_df)
    
    assert schema['column_count'] == 5
    assert schema['row_count'] == 5
    assert 'id' in schema['columns']
    assert schema['columns']['age']['dtype'] == 'int64'
    assert schema['columns']['salary']['dtype'] == 'float64'
    assert schema['columns']['name']['dtype'] == 'object'

def test_validate_schema_perfect_match(clean_df, baseline_schema):
    """Test validation when schema matches perfectly."""
    agent = SchemaGuardianAgent(baseline_schema=baseline_schema)
    report = agent.validate_schema(clean_df)
    
    assert report.passed is True
    assert report.total_issues == 0
    assert len(report.issues) == 0

def test_validate_schema_missing_column(clean_df, baseline_schema):
    """Test detection of missing columns."""
    df = clean_df.drop(columns=['salary'])
    agent = SchemaGuardianAgent(baseline_schema=baseline_schema)
    report = agent.validate_schema(df)
    
    assert report.passed is False
    assert any(i['type'] == 'missing_column' and i['column'] == 'salary' for i in report.issues)

def test_validate_schema_extra_column(clean_df, baseline_schema):
    """Test detection of extra columns."""
    df = clean_df.copy()
    df['extra'] = 'unexpected'
    agent = SchemaGuardianAgent(baseline_schema=baseline_schema)
    report = agent.validate_schema(df)
    
    # Extra columns are warnings (medium severity), so passed should still be True depending on strictness
    # In implementation: passed = len(critical) == 0 and len(high) == 0
    # extra_column is medium severity
    assert report.passed is True 
    assert any(i['type'] == 'extra_column' and i['column'] == 'extra' for i in report.issues)

def test_validate_schema_type_mismatch(baseline_schema):
    """Test detection of type mismatches."""
    data = {
        'id': [1, 2],
        'name': ['A', 'B'],
        'age': ['25', '30'],  # String instead of int
        'salary': [50000.0, 60000.0],
        'email': ['a@a.com', 'b@b.com']
    }
    df = pd.DataFrame(data)
    
    agent = SchemaGuardianAgent(baseline_schema=baseline_schema)
    report = agent.validate_schema(df)
    
    assert report.passed is False
    assert any(i['type'] == 'type_mismatch' and i['column'] == 'age' for i in report.issues)

def test_validate_schema_null_violation(clean_df, baseline_schema):
    """Test detection of null values in non-nullable columns."""
    df = clean_df.copy()
    df.loc[0, 'name'] = None
    
    agent = SchemaGuardianAgent(baseline_schema=baseline_schema)
    report = agent.validate_schema(df)
    
    # constraint_violation is high severity if > 5%, medium otherwise
    # 1/5 = 20% > 5%, so should be high severity -> passed = False
    assert report.passed is False
    assert any(i['type'] == 'constraint_violation' and i['column'] == 'name' for i in report.issues)
