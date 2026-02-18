"""Auto-Repair Agent - ML-powered automatic data repair."""
from typing import Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
from sklearn.impute import KNNImputer
from sklearn.preprocessing import StandardScaler
import re


class RepairAction:
    """Represents a single repair action."""
    
    def __init__(
        self,
        column: str,
        row_index: int,
        original_value,
        repaired_value,
        repair_type: str,
        confidence: float,
        reasoning: str
    ):
        self.column = column
        self.row_index = row_index
        self.original_value = original_value
        self.repaired_value = repaired_value
        self.repair_type = repair_type
        self.confidence = confidence
        self.reasoning = reasoning
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            'column': self.column,
            'row_index': self.row_index,
            'original_value': str(self.original_value) if self.original_value is not None else None,
            'repaired_value': str(self.repaired_value) if self.repaired_value is not None else None,
            'repair_type': self.repair_type,
            'confidence': self.confidence,
            'reasoning': self.reasoning
        }


class MLBasedRepair:
    """ML-powered automatic data repair."""
    
    def __init__(self, n_neighbors: int = 5):
        """Initialize ML repair.
        
        Args:
            n_neighbors: Number of neighbors for KNN imputation
        """
        self.imputer = KNNImputer(n_neighbors=n_neighbors, weights='distance')
        self.scaler = StandardScaler()
        self.is_fitted = False
        self.numeric_cols = []
    
    def fit(self, clean_data: pd.DataFrame):
        """Train on clean historical data.
        
        Args:
            clean_data: Clean baseline data
        """
        self.numeric_cols = clean_data.select_dtypes(include=[np.number]).columns.tolist()
        
        if len(self.numeric_cols) > 0:
            # Fit scaler and imputer
            scaled_data = self.scaler.fit_transform(clean_data[self.numeric_cols])
            self.imputer.fit(scaled_data)
            self.is_fitted = True
    
    def repair_missing_values(self, data: pd.DataFrame) -> Tuple[pd.DataFrame, List[RepairAction]]:
        """Repair missing values using KNN.
        
        Args:
            data: Data with missing values
            
        Returns:
            Tuple of (repaired data, list of repair actions)
        """
        if not self.is_fitted or len(self.numeric_cols) == 0:
            return data, []
        
        repair_actions = []
        data_repaired = data.copy()
        
        # Find missing values in numeric columns
        for col in self.numeric_cols:
            if col not in data.columns:
                continue
            
            missing_mask = data[col].isnull()
            if not missing_mask.any():
                continue
            
            # Scale
            scaled_data = self.scaler.transform(data[self.numeric_cols])
            
            # Impute
            repaired_scaled = self.imputer.transform(scaled_data)
            
            # Inverse scale
            repaired = self.scaler.inverse_transform(repaired_scaled)
            
            # Update dataframe
            repaired_df = pd.DataFrame(repaired, columns=self.numeric_cols, index=data.index)
            
            # Track repairs
            for idx in data[missing_mask].index:
                original = data.loc[idx, col]
                new_value = repaired_df.loc[idx, col]
                
                repair_actions.append(RepairAction(
                    column=col,
                    row_index=int(idx),
                    original_value=original,
                    repaired_value=float(new_value),
                    repair_type='knn_imputation',
                    confidence=0.7,  # Base confidence for KNN
                    reasoning=f'Imputed using {self.imputer.n_neighbors} nearest neighbors'
                ))
            
            data_repaired[col] = repaired_df[col]
        
        return data_repaired, repair_actions


class PatternBasedRepair:
    """Pattern-based repair using regex and rules."""
    
    @staticmethod
    def repair_email(value: str) -> Tuple[Optional[str], float]:
        """Attempt to repair malformed email.
        
        Args:
            value: Email string
            
        Returns:
            Tuple of (repaired email, confidence)
        """
        if not isinstance(value, str):
            return None, 0.0
        
        # Common email typos
        fixes = {
            r'@gmail\.co$': '@gmail.com',
            r'@yahoo\.co$': '@yahoo.com',
            r'@hotmail\.co$': '@hotmail.com',
            r'@@': '@',
            r'\.\.': '.',
        }
        
        repaired = value
        confidence = 0.0
        
        for pattern, replacement in fixes.items():
            if re.search(pattern, repaired):
                repaired = re.sub(pattern, replacement, repaired)
                confidence = 0.9
        
        # Validate email format
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if re.match(email_pattern, repaired):
            return repaired, max(confidence, 0.5)
        
        return None, 0.0
    
    @staticmethod
    def repair_phone(value: str) -> Tuple[Optional[str], float]:
        """Attempt to repair phone number.
        
        Args:
            value: Phone number string
            
        Returns:
            Tuple of (repaired phone, confidence)
        """
        if not isinstance(value, str):
            return None, 0.0
        
        # Remove common formatting
        cleaned = re.sub(r'[^\d+]', '', value)
        
        # US phone number (10 digits)
        if len(cleaned) == 10 and cleaned.isdigit():
            formatted = f'({cleaned[:3]}) {cleaned[3:6]}-{cleaned[6:]}'
            return formatted, 0.8
        
        # International format
        if len(cleaned) >= 10 and cleaned.startswith('+'):
            return cleaned, 0.7
        
        return None, 0.0
    
    @staticmethod
    def repair_whitespace(value: str) -> Tuple[str, float]:
        """Repair excessive whitespace.
        
        Args:
            value: String value
            
        Returns:
            Tuple of (repaired string, confidence)
        """
        if not isinstance(value, str):
            return value, 0.0
        
        original_len = len(value)
        repaired = ' '.join(value.split())
        
        if len(repaired) < original_len:
            return repaired, 0.95
        
        return value, 0.0


class AutoRepairAgent:
    """Complete auto-repair agent."""
    
    def __init__(self, baseline_data: Optional[pd.DataFrame] = None, config: Optional[Dict] = None):
        """Initialize Auto-Repair Agent.
        
        Args:
            baseline_data: Clean baseline data for training
            config: Configuration parameters
        """
        self.config = config or {}
        self.ml_repair = MLBasedRepair(
            n_neighbors=self.config.get('knn_n_neighbors', 5)
        )
        self.pattern_repair = PatternBasedRepair()
        
        if baseline_data is not None:
            self.ml_repair.fit(baseline_data)
    
    def repair_dataset(self, data: pd.DataFrame, min_confidence: float = 0.7) -> Dict:
        """Repair entire dataset.
        
        Args:
            data: Dataset to repair
            min_confidence: Minimum confidence threshold for applying repairs
            
        Returns:
            Dictionary with repair results
        """
        all_repairs = []
        repaired_data = data.copy()
        
        # 1. ML-based repair for missing numeric values
        if self.ml_repair.is_fitted:
            repaired_data, ml_repairs = self.ml_repair.repair_missing_values(repaired_data)
            all_repairs.extend([r for r in ml_repairs if r.confidence >= min_confidence])
        
        # 2. Pattern-based repairs
        for col in repaired_data.columns:
            col_lower = col.lower()
            
            # Email repair
            if 'email' in col_lower:
                for idx, value in repaired_data[col].items():
                    if pd.isna(value):
                        continue
                    
                    repaired_val, conf = self.pattern_repair.repair_email(str(value))
                    if repaired_val and conf >= min_confidence and repaired_val != value:
                        all_repairs.append(RepairAction(
                            column=col,
                            row_index=int(idx),
                            original_value=value,
                            repaired_value=repaired_val,
                            repair_type='email_pattern',
                            confidence=conf,
                            reasoning='Fixed email format using pattern matching'
                        ))
                        repaired_data.loc[idx, col] = repaired_val
            
            # Phone repair
            elif 'phone' in col_lower:
                for idx, value in repaired_data[col].items():
                    if pd.isna(value):
                        continue
                    
                    repaired_val, conf = self.pattern_repair.repair_phone(str(value))
                    if repaired_val and conf >= min_confidence and repaired_val != value:
                        all_repairs.append(RepairAction(
                            column=col,
                            row_index=int(idx),
                            original_value=value,
                            repaired_value=repaired_val,
                            repair_type='phone_pattern',
                            confidence=conf,
                            reasoning='Standardized phone number format'
                        ))
                        repaired_data.loc[idx, col] = repaired_val
            
            # Whitespace cleanup for string columns
            elif pd.api.types.is_string_dtype(repaired_data[col]):
                for idx, value in repaired_data[col].items():
                    if pd.isna(value):
                        continue
                    
                    repaired_val, conf = self.pattern_repair.repair_whitespace(str(value))
                    if conf >= min_confidence and repaired_val != value:
                        all_repairs.append(RepairAction(
                            column=col,
                            row_index=int(idx),
                            original_value=value,
                            repaired_value=repaired_val,
                            repair_type='whitespace_cleanup',
                            confidence=conf,
                            reasoning='Removed excessive whitespace'
                        ))
                        repaired_data.loc[idx, col] = repaired_val
        
        return {
            'repaired_data': repaired_data,
            'total_repairs': len(all_repairs),
            'repairs_by_type': self._group_repairs_by_type(all_repairs),
            'repairs': [r.to_dict() for r in all_repairs],
            'summary': {
                'columns_repaired': len(set(r.column for r in all_repairs)),
                'rows_affected': len(set(r.row_index for r in all_repairs)),
                'avg_confidence': sum(r.confidence for r in all_repairs) / len(all_repairs) if all_repairs else 0
            }
        }
    
    def _group_repairs_by_type(self, repairs: List[RepairAction]) -> Dict:
        """Group repairs by type.
        
        Args:
            repairs: List of repair actions
            
        Returns:
            Dictionary of repair counts by type
        """
        counts = {}
        for repair in repairs:
            counts[repair.repair_type] = counts.get(repair.repair_type, 0) + 1
        return counts
