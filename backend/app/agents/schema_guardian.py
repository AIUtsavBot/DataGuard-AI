"""Schema Guardian Agent - Validates schemas and detects drift."""
from typing import Dict, List, Optional
from dataclasses import dataclass, field, asdict
from datetime import datetime
import pandas as pd
import json


@dataclass
class SchemaIssue:
    """Represents a schema validation issue."""
    type: str  # 'type_mismatch', 'missing_column', 'extra_column', 'constraint_violation'
    severity: str  # 'low', 'medium', 'high', 'critical'
    column: Optional[str]
    message: str
    details: Dict
    recommended_action: str


@dataclass
class SchemaValidationReport:
    """Schema validation report."""
    passed: bool
    total_issues: int
    issues: List[Dict]
    schema: Dict
    timestamp: str

    def model_dump(self) -> Dict:
        """Convert to dictionary (compatible with Pydantic API)."""
        return {
            'passed': self.passed,
            'total_issues': self.total_issues,
            'issues': self.issues,
            'schema': self.schema,
            'timestamp': self.timestamp
        }


class SchemaGuardianAgent:
    """Agent responsible for schema validation and drift detection."""
    
    def __init__(self, baseline_schema: Optional[Dict] = None):
        """Initialize Schema Guardian.
        
        Args:
            baseline_schema: Expected schema to validate against
        """
        self.baseline_schema = baseline_schema
        self.detected_issues: List[SchemaIssue] = []
    
    def infer_schema(self, df: pd.DataFrame) -> Dict:
        """Infer schema from a DataFrame.
        
        Args:
            df: DataFrame to infer schema from
            
        Returns:
            Dictionary representing the schema
        """
        schema = {
            'columns': {},
            'row_count': len(df),
            'column_count': len(df.columns)
        }
        
        for column in df.columns:
            col_data = df[column]
            
            # Determine data type
            dtype = str(col_data.dtype)
            
            # Calculate statistics
            null_count = col_data.isnull().sum()
            null_percentage = (null_count / len(df)) * 100 if len(df) > 0 else 0
            
            unique_count = col_data.nunique()
            
            column_info = {
                'dtype': dtype,
                'nullable': bool(null_count > 0),
                'null_count': int(null_count),
                'null_percentage': float(null_percentage),
                'unique_count': int(unique_count)
            }
            
            # Add type-specific statistics
            if pd.api.types.is_numeric_dtype(col_data):
                column_info.update({
                    'min': float(col_data.min()) if not col_data.empty else None,
                    'max': float(col_data.max()) if not col_data.empty else None,
                    'mean': float(col_data.mean()) if not col_data.empty else None,
                    'std': float(col_data.std()) if not col_data.empty else None
                })
            elif pd.api.types.is_string_dtype(col_data):
                non_null = col_data.dropna()
                if len(non_null) > 0:
                    column_info.update({
                        'min_length': int(non_null.str.len().min()),
                        'max_length': int(non_null.str.len().max()),
                        'avg_length': float(non_null.str.len().mean())
                    })
            
            schema['columns'][column] = column_info
        
        return schema
    
    def validate_schema(self, current_df: pd.DataFrame, baseline_schema: Optional[Dict] = None) -> SchemaValidationReport:
        """Validate DataFrame schema against baseline.
        
        Args:
            current_df: DataFrame to validate
            baseline_schema: Expected schema (uses self.baseline_schema if not provided)
            
        Returns:
            SchemaValidationReport with validation results
        """
        self.detected_issues = []
        
        # Infer current schema
        current_schema = self.infer_schema(current_df)
        
        # Use provided baseline or instance baseline
        baseline = baseline_schema or self.baseline_schema
        
        if baseline is None:
            # Create a dummy baseline to allow intrinsic checks to run
            # We won't compare against it, but we'll run intrinsic checks below
            baseline = {'columns': {}}
            
        # Intrinsic Checks (Run regardless of baseline)
        self._perform_intrinsic_validation(current_df, current_schema)
        
        # Check for missing columns
        baseline_columns = set(baseline['columns'].keys())
        current_columns = set(current_schema['columns'].keys())
        
        missing_columns = baseline_columns - current_columns
        extra_columns = current_columns - baseline_columns
        
        for col in missing_columns:
            self.detected_issues.append(SchemaIssue(
                type='missing_column',
                severity='critical',
                column=col,
                message=f'Column "{col}" is missing from the dataset',
                details={'expected': True, 'found': False},
                recommended_action='Add the missing column or update schema expectations'
            ))
        
        for col in extra_columns:
            self.detected_issues.append(SchemaIssue(
                type='extra_column',
                severity='medium',
                column=col,
                message=f'Unexpected column "{col}" found in dataset',
                details={'expected': False, 'found': True},
                recommended_action='Remove column or update schema to include it'
            ))
        
        # Check data types for common columns
        for col in baseline_columns & current_columns:
            baseline_type = baseline['columns'][col]['dtype']
            current_type = current_schema['columns'][col]['dtype']
            
            if not self._types_compatible(baseline_type, current_type):
                self.detected_issues.append(SchemaIssue(
                    type='type_mismatch',
                    severity='high',
                    column=col,
                    message=f'Data type mismatch for column "{col}"',
                    details={
                        'expected_type': baseline_type,
                        'actual_type': current_type
                    },
                    recommended_action='Convert column to expected type or update schema'
                ))
            
            # Check nullability
            baseline_nullable = baseline['columns'][col].get('nullable', True)
            current_has_nulls = current_schema['columns'][col]['null_count'] > 0
            
            if not baseline_nullable and current_has_nulls:
                null_pct = current_schema['columns'][col]['null_percentage']
                self.detected_issues.append(SchemaIssue(
                    type='constraint_violation',
                    severity='high' if null_pct > 5 else 'medium',
                    column=col,
                    message=f'Column "{col}" contains null values but should not be nullable',
                    details={
                        'null_count': current_schema['columns'][col]['null_count'],
                        'null_percentage': null_pct
                    },
                    recommended_action='Remove or impute null values'
                ))
        
        # Determine if validation passed
        critical_issues = [i for i in self.detected_issues if i.severity == 'critical']
        high_issues = [i for i in self.detected_issues if i.severity == 'high']
        
        passed = len(critical_issues) == 0 and len(high_issues) == 0
        
        return SchemaValidationReport(
            passed=passed,
            total_issues=len(self.detected_issues),
            issues=[self._issue_to_dict(issue) for issue in self.detected_issues],
            schema=current_schema,
            timestamp=datetime.now().isoformat()
        )
    
    def _types_compatible(self, type1: str, type2: str) -> bool:
        """Check if two data types are compatible.
        
        Args:
            type1: First type
            type2: Second type
            
        Returns:
            True if types are compatible
        """
        # Define type compatibility groups
        int_types = ['int64', 'int32', 'int16', 'int8']
        float_types = ['float64', 'float32', 'float16']
        string_types = ['object', 'string']
        
        # Check if both are numeric (int/float are compatible)
        if (type1 in int_types or type1 in float_types) and \
           (type2 in int_types or type2 in float_types):
            return True
        
        # Check if both are strings
        if type1 in string_types and type2 in string_types:
            return True
        
        # Exact match
        return type1 == type2
    
    def _issue_to_dict(self, issue: SchemaIssue) -> Dict:
        """Convert SchemaIssue to dictionary.
        
        Args:
            issue: SchemaIssue object
            
        Returns:
            Dictionary representation
        """
        return {
            'type': issue.type,
            'severity': issue.severity,
            'column': issue.column,
            'message': issue.message,
            'details': issue.details,
            'recommended_action': issue.recommended_action
        }

    def _perform_intrinsic_validation(self, df: pd.DataFrame, schema: Dict):
        """Perform checks that don't require a baseline."""
        row_count = schema['row_count']
        if row_count == 0:
            return

        # 1. Check for Duplicate Rows
        duplicate_count = df.duplicated().sum()
        if duplicate_count > 0:
            self.detected_issues.append(SchemaIssue(
                type='duplicate_rows',
                severity='medium',
                column=None,
                message=f'Dataset contains {duplicate_count} duplicate rows',
                details={'duplicate_count': int(duplicate_count)},
                recommended_action='Remove duplicate rows'
            ))

        # 2. Column-level Checks
        for col, info in schema['columns'].items():
            # Check for High Null Rate
            null_pct = info['null_percentage']
            if null_pct > 80:
                self.detected_issues.append(SchemaIssue(
                    type='high_null_rate',
                    severity='high',
                    column=col,
                    message=f'Column "{col}" is mostly empty ({null_pct:.1f}% null)',
                    details={'null_percentage': null_pct},
                    recommended_action='Drop column or impute missing values'
                ))
            elif null_pct > 20:
                self.detected_issues.append(SchemaIssue(
                    type='high_null_rate',
                    severity='medium',
                    column=col,
                    message=f'Column "{col}" has significant missing data ({null_pct:.1f}% null)',
                    details={'null_percentage': null_pct},
                    recommended_action='Impute missing values'
                ))

            # Check for Constant Columns
            if info['unique_count'] == 1 and row_count > 1:
                self.detected_issues.append(SchemaIssue(
                    type='constant_column',
                    severity='low',
                    column=col,
                    message=f'Column "{col}" contains only one unique value',
                    details={'unique_count': 1},
                    recommended_action='Verify if this column is needed'
                ))

    def _perform_intrinsic_validation(self, df: pd.DataFrame, schema: Dict):
        """Perform checks that don't require a baseline."""
        row_count = schema['row_count']
        if row_count == 0:
            return

        # 1. Check for Duplicate Rows
        duplicate_count = df.duplicated().sum()
        if duplicate_count > 0:
            self.detected_issues.append(SchemaIssue(
                type='duplicate_rows',
                severity='medium',
                column=None,
                message=f'Dataset contains {duplicate_count} duplicate rows',
                details={'duplicate_count': int(duplicate_count)},
                recommended_action='Remove duplicate rows'
            ))

        # 2. Column-level Checks
        for col, info in schema['columns'].items():
            # Check for High Null Rate
            null_pct = info['null_percentage']
            if null_pct > 80:
                self.detected_issues.append(SchemaIssue(
                    type='high_null_rate',
                    severity='high',
                    column=col,
                    message=f'Column "{col}" is mostly empty ({null_pct:.1f}% null)',
                    details={'null_percentage': null_pct},
                    recommended_action='Drop column or impute missing values'
                ))
            elif null_pct > 20:
                self.detected_issues.append(SchemaIssue(
                    type='high_null_rate',
                    severity='medium',
                    column=col,
                    message=f'Column "{col}" has significant missing data ({null_pct:.1f}% null)',
                    details={'null_percentage': null_pct},
                    recommended_action='Impute missing values'
                ))

            # Check for Constant Columns
            if info['unique_count'] == 1 and row_count > 1:
                self.detected_issues.append(SchemaIssue(
                    type='constant_column',
                    severity='low',
                    column=col,
                    message=f'Column "{col}" contains only one unique value',
                    details={'unique_count': 1},
                    recommended_action='Verify if this column is needed'
                ))
