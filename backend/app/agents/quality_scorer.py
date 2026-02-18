"""Quality Scorer Agent - Multi-dimensional quality assessment."""
from typing import Dict, List, Optional
import pandas as pd
import numpy as np


class QualityDimension:
    """Represents a quality dimension score."""
    
    def __init__(self, name: str, score: float, weight: float, details: Dict):
        self.name = name
        self.score = score  # 0-100
        self.weight = weight  # 0-1
        self.details = details
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            'name': self.name,
            'score': self.score,
            'weight': self.weight,
            'details': self.details
        }


class QualityScorerAgent:
    """Agent for calculating multi-dimensional quality scores."""
    
    def __init__(self, config: Optional[Dict] = None):
        """Initialize Quality Scorer.
        
        Args:
            config: Configuration with custom weights
        """
        self.config = config or {}
        
        # Default weights for quality dimensions
        self.weights = {
            'completeness': self.config.get('weight_completeness', 0.25),
            'validity': self.config.get('weight_validity', 0.20),
            'consistency': self.config.get('weight_consistency', 0.15),
            'accuracy': self.config.get('weight_accuracy', 0.20),
            'uniqueness': self.config.get('weight_uniqueness', 0.10),
            'timeliness': self.config.get('weight_timeliness', 0.10)
        }
    
    def calculate_completeness(self, df: pd.DataFrame) -> QualityDimension:
        """Calculate completeness score.
        
        Args:
            df: DataFrame to assess
            
        Returns:
            QualityDimension for completeness
        """
        total_cells = df.shape[0] * df.shape[1]
        missing_cells = df.isnull().sum().sum()
        filled_cells = total_cells - missing_cells
        
        score = (filled_cells / total_cells * 100) if total_cells > 0 else 0
        
        return QualityDimension(
            name='Completeness',
            score=score,
            weight=self.weights['completeness'],
            details={
                'total_cells': int(total_cells),
                'filled_cells': int(filled_cells),
                'missing_cells': int(missing_cells),
                'fill_rate': f'{score:.2f}%',
                'columns_with_nulls': df.columns[df.isnull().any()].tolist()
            }
        )
    
    def calculate_validity(self, df: pd.DataFrame, schema: Optional[Dict] = None) -> QualityDimension:
        """Calculate validity score based on data type conformance.
        
        Args:
            df: DataFrame to assess
            schema: Expected schema
            
        Returns:
            QualityDimension for validity
        """
        if schema is None:
            # Without schema, check for basic validity
            total_values = df.shape[0] * df.shape[1]
            valid_values = total_values  # Assume all are valid
            score = 100.0
            
            return QualityDimension(
                name='Validity',
                score=score,
                weight=self.weights['validity'],
                details={
                    'total_values': int(total_values),
                    'valid_values': int(valid_values),
                    'note': 'No schema provided for validation'
                }
            )
        
        # With schema, validate types
        total_values = 0
        valid_values = 0
        type_errors = {}
        
        for col in df.columns:
            if col not in schema.get('columns', {}):
                continue
            
            expected_type = schema['columns'][col].get('dtype', 'object')
            col_values = df[col].dropna()
            total_values += len(col_values)
            
            # Type checking (simplified)
            if 'int' in expected_type or 'float' in expected_type:
                valid = col_values.apply(lambda x: isinstance(x, (int, float, np.integer, np.floating)))
                valid_count = valid.sum()
                valid_values += valid_count
                
                if valid_count < len(col_values):
                    type_errors[col] = len(col_values) - valid_count
            else:
                # For non-numeric, assume valid
                valid_values += len(col_values)
        
        score = (valid_values / total_values * 100) if total_values > 0 else 100
        
        return QualityDimension(
            name='Validity',
            score=score,
            weight=self.weights['validity'],
            details={
                'total_values': int(total_values),
                'valid_values': int(valid_values),
                'type_errors': type_errors
            }
        )
    
    def calculate_consistency(self, df: pd.DataFrame) -> QualityDimension:
        """Calculate consistency score.
        
        Args:
            df: DataFrame to assess
            
        Returns:
            QualityDimension for consistency
        """
        # Check format consistency for string columns
        total_string_cols = 0
        consistent_cols = 0
        inconsistencies = {}
        
        for col in df.select_dtypes(include=['object', 'string']).columns:
            total_string_cols += 1
            non_null = df[col].dropna()
            
            if len(non_null) == 0:
                continue
            
            # Check for mixed case
            has_upper = non_null.str.isupper().any()
            has_lower = non_null.str.islower().any()
            has_title = non_null.str.istitle().any()
            
            mixed_case_count = sum([has_upper, has_lower, has_title])
            
            if mixed_case_count <= 1:
                consistent_cols += 1
            else:
                inconsistencies[col] = 'Mixed case formatting'
        
        score = (consistent_cols / total_string_cols * 100) if total_string_cols > 0 else 100
        
        return QualityDimension(
            name='Consistency',
            score=score,
            weight=self.weights['consistency'],
            details={
                'total_columns_checked': total_string_cols,
                'consistent_columns': consistent_cols,
                'inconsistencies': inconsistencies
            }
        )
    
    def calculate_uniqueness(self, df: pd.DataFrame) -> QualityDimension:
        """Calculate uniqueness score based on duplicate detection.
        
        Args:
            df: DataFrame to assess
            
        Returns:
            QualityDimension for uniqueness
        """
        total_rows = len(df)
        duplicate_rows = df.duplicated().sum()
        unique_rows = total_rows - duplicate_rows
        
        score = (unique_rows / total_rows * 100) if total_rows > 0 else 100
        
        return QualityDimension(
            name='Uniqueness',
            score=score,
            weight=self.weights['uniqueness'],
            details={
                'total_rows': int(total_rows),
                'unique_rows': int(unique_rows),
                'duplicate_rows': int(duplicate_rows),
                'duplicate_rate': f'{(duplicate_rows / total_rows * 100):.2f}%' if total_rows > 0 else '0%'
            }
        )
    
    def calculate_overall_quality(self, df: pd.DataFrame, schema: Optional[Dict] = None) -> Dict:
        """Calculate overall quality score across all dimensions.
        
        Args:
            df: DataFrame to assess
            schema: Optional schema for validation
            
        Returns:
            Dictionary with comprehensive quality assessment
        """
        # Calculate each dimension
        completeness = self.calculate_completeness(df)
        validity = self.calculate_validity(df, schema)
        consistency = self.calculate_consistency(df)
        uniqueness = self.calculate_uniqueness(df)
        
        # Accuracy and timeliness require external reference data
        # For now, assign default scores
        accuracy = QualityDimension(
            name='Accuracy',
            score=80.0,  # Default assumption
            weight=self.weights['accuracy'],
            details={'note': 'Requires reference data for full assessment'}
        )
        
        timeliness = QualityDimension(
            name='Timeliness',
            score=90.0,  # Default assumption
            weight=self.weights['timeliness'],
            details={'note': 'Requires timestamp information'}
        )
        
        dimensions = [completeness, validity, consistency, accuracy, uniqueness, timeliness]
        
        # Calculate weighted overall score
        overall_score = sum(d.score * d.weight for d in dimensions)
        
        # Determine quality grade
        if overall_score >= 90:
            grade = 'Excellent'
        elif overall_score >= 75:
            grade = 'Good'
        elif overall_score >= 60:
            grade = 'Fair'
        else:
            grade = 'Poor'
        
        return {
            'overall_score': round(overall_score, 2),
            'grade': grade,
            'dimensions': [d.to_dict() for d in dimensions],
            'summary': {
                'highest_dimension': max(dimensions, key=lambda d: d.score).name,
                'lowest_dimension': min(dimensions, key=lambda d: d.score).name,
                'total_dimensions': len(dimensions)
            },
            'recommendations': self._generate_recommendations(dimensions)
        }
    
    def _generate_recommendations(self, dimensions: list) -> List[str]:
        """Generate recommendations based on dimension scores.
        
        Args:
            dimensions: List of QualityDimension objects
            
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        for dim in dimensions:
            if dim.score < 70:
                if dim.name == 'Completeness':
                    recommendations.append('Address missing values through imputation or data collection')
                elif dim.name == 'Validity':
                    recommendations.append('Validate and correct data type mismatches')
                elif dim.name == 'Consistency':
                    recommendations.append('Standardize data formats and naming conventions')
                elif dim.name == 'Uniqueness':
                    recommendations.append('Investigate and remove duplicate records')
        
        if not recommendations:
            recommendations.append('Data quality is good. Continue monitoring.')
        
        return recommendations
