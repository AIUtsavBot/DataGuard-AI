"""Semantic Validator Agent - LLM-powered context-aware validation."""
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import json
import random
import re


@dataclass
class ValidationIssue:
    """Single semantic validation issue."""
    field: str
    severity: str  # low, medium, high, or critical
    issue_type: str
    explanation: str
    confidence: float
    suggested_action: str
    suggested_value: Optional[str] = None

    def model_dump(self) -> Dict:
        """Convert to dictionary."""
        result = {
            'field': self.field,
            'severity': self.severity,
            'issue_type': self.issue_type,
            'explanation': self.explanation,
            'confidence': self.confidence,
            'suggested_action': self.suggested_action,
        }
        if self.suggested_value is not None:
            result['suggested_value'] = self.suggested_value
        return result


@dataclass
class SemanticValidationResult:
    """Complete validation result for a record."""
    record_id: str
    is_valid: bool
    overall_confidence: float
    issues: List[ValidationIssue]
    reasoning: str

    def model_dump(self) -> Dict:
        """Convert to dictionary."""
        return {
            'record_id': self.record_id,
            'is_valid': self.is_valid,
            'overall_confidence': self.overall_confidence,
            'issues': [i.model_dump() for i in self.issues],
            'reasoning': self.reasoning
        }


class SemanticValidatorAgent:
    """LLM-powered semantic validation agent."""
    
    def __init__(
        self,
        domain: str = "general",
        api_key: Optional[str] = None,
        use_llm: bool = True
    ):
        """Initialize Semantic Validator.
        
        Args:
            domain: Business domain (e.g., 'healthcare', 'finance', 'ecommerce')
            api_key: OpenAI API key
            use_llm: Whether to use actual LLM (False for testing/demo)
        """
        self.domain = domain
        self.use_llm = use_llm
        
        # Initialize LLM if enabled and API key provided
        if use_llm and api_key:
            try:
                from langchain_openai import ChatOpenAI
                from langchain_core.prompts import PromptTemplate
                
                self.llm = ChatOpenAI(
                    model="gpt-4o-mini",
                    temperature=0,
                    api_key=api_key
                )
                
                self.prompt_template = self._create_prompt_template()
                self.llm_enabled = True
                
            except (ImportError, TypeError, Exception) as e:
                print(f"Warning: LLM not available ({type(e).__name__}: {e}), using rule-based validation")
                self.llm_enabled = False
        else:
            self.llm_enabled = False
    
    def _create_prompt_template(self):
        """Create prompt template for LLM validation."""
        from langchain_core.prompts import PromptTemplate
        
        template = """You are a data quality expert for a {domain} company.

## Schema Information
{schema_info}

## Business Rules
{business_rules}

## Historical Statistics
Based on analysis of historical records:
{historical_stats}

## Record to Validate
{record}

## Task
Validate each field for semantic correctness. Consider:
1. Is the value plausible in this business context?
2. Does it contradict other fields or business rules?
3. Does it match expected patterns?
4. Are there semantic inconsistencies?

{format_instructions}

IMPORTANT:
- Only flag clear issues (be conservative)
- Explain in business terms
- Provide actionable suggestions
"""
        
        return PromptTemplate(
            template=template,
            input_variables=[
                "domain", "schema_info", "business_rules",
                "historical_stats", "record"
            ],
            partial_variables={
                "format_instructions": "Return a JSON object with: record_id, is_valid (bool), overall_confidence (0-1), issues (list of objects with field, severity, issue_type, explanation, confidence, suggested_action), reasoning (string)."
            }
        )
    
    def validate_record(
        self,
        record: Dict,
        schema: Dict,
        business_rules: List[str],
        historical_stats: Dict
    ) -> SemanticValidationResult:
        """Validate single record.
        
        Args:
            record: Record to validate
            schema: Schema information
            business_rules: List of business rules
            historical_stats: Historical statistics for context
            
        Returns:
            SemanticValidationResult
        """
        if self.llm_enabled:
            return self._validate_with_llm(record, schema, business_rules, historical_stats)
        else:
            return self._validate_with_rules(record, schema, historical_stats)
    
    def _validate_with_llm(
        self,
        record: Dict,
        schema: Dict,
        business_rules: List[str],
        historical_stats: Dict
    ) -> SemanticValidationResult:
        """Validate using LLM."""
        # Format inputs
        schema_info = json.dumps(schema, indent=2)
        business_rules_text = "\n".join(f"- {rule}" for rule in business_rules)
        historical_stats_text = json.dumps(historical_stats, indent=2)
        record_text = json.dumps(record, indent=2)
        
        # Create prompt
        prompt = self.prompt_template.format(
            domain=self.domain,
            schema_info=schema_info,
            business_rules=business_rules_text,
            historical_stats=historical_stats_text,
            record=record_text
        )
        
        # Call LLM
        try:
            response = self.llm.invoke(prompt).content
        except Exception as e:
            print(f"LLM call failed: {e}. Falling back to rules.")
            self.llm_enabled = False
            return self._validate_with_rules(record, schema, historical_stats)
        
        # Parse result manually
        try:
            result_data = json.loads(response)
            issues = [
                ValidationIssue(**issue) for issue in result_data.get('issues', [])
            ]
            result = SemanticValidationResult(
                record_id=str(record.get('id', 'unknown')),
                is_valid=result_data.get('is_valid', True),
                overall_confidence=result_data.get('overall_confidence', 0.5),
                issues=issues,
                reasoning=result_data.get('reasoning', '')
            )
        except (json.JSONDecodeError, KeyError, TypeError):
            result = SemanticValidationResult(
                record_id=str(record.get('id', 'unknown')),
                is_valid=True,
                overall_confidence=0.5,
                issues=[],
                reasoning=f'LLM response could not be parsed: {response[:200]}'
            )
        
        return result
    
    def _validate_with_rules(
        self,
        record: Dict,
        schema: Dict,
        historical_stats: Dict
    ) -> SemanticValidationResult:
        """Validate using rule-based approach (fallback when LLM not available)."""
        issues = []
        record_id = str(record.get('id', 'unknown'))
        
        # Rule 1: Check for extreme outliers in numeric fields
        for field, value in record.items():
            if field not in schema.get('columns', {}):
                continue
            
            col_info = schema['columns'][field]
            
            # Check numeric outliers
            if isinstance(value, (int, float)) and col_info.get('mean') is not None:
                mean = col_info['mean']
                std = col_info.get('std', 0)
                
                if std > 0:
                    z_score = abs((value - mean) / std)
                    
                    if z_score > 5:  # Extreme outlier
                        issues.append(ValidationIssue(
                            field=field,
                            severity='high' if z_score > 6 else 'medium',
                            issue_type='extreme_outlier',
                            explanation=f'Value {value} is {z_score:.2f} standard deviations from mean ({mean:.2f})',
                            confidence=min(0.9, z_score / 10),
                            suggested_action='Verify this value is correct'
                        ))
            
            # Check string length anomalies
            if isinstance(value, str) and col_info.get('avg_length') is not None:
                avg_len = col_info['avg_length']
                actual_len = len(value)
                
                if actual_len > avg_len * 3:  # 3x longer than average
                    issues.append(ValidationIssue(
                        field=field,
                        severity='medium',
                        issue_type='abnormal_length',
                        explanation=f'String length ({actual_len}) is much longer than average ({avg_len:.0f})',
                        confidence=0.7,
                        suggested_action='Check for data concatenation errors'
                    ))
        
        # Rule 2: Check for suspicious patterns
        for field, value in record.items():
            if isinstance(value, str):
                # Check for placeholder values
                placeholders = ['unknown', 'n/a', 'null', 'none', 'test', 'placeholder']
                if value.lower() in placeholders:
                    issues.append(ValidationIssue(
                        field=field,
                        severity='medium',
                        issue_type='placeholder_value',
                        explanation=f'Field contains placeholder value: "{value}"',
                        confidence=0.95,
                        suggested_action='Replace with actual value or mark as NULL'
                    ))
            
            # Rule 3: Check for Email format if field name suggests email
            if isinstance(value, str) and 'email' in field.lower():
                email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
                if not re.match(email_regex, value):
                    issues.append(ValidationIssue(
                        field=field,
                        severity='high',
                        issue_type='invalid_format',
                        explanation=f'Invalid email format: "{value}"',
                        confidence=0.9,
                        suggested_action='Correct email format'
                    ))

            # Rule 4: Check for Negative Values in likely positive fields
            if isinstance(value, (int, float)) and value < 0:
                positive_fields = ['age', 'price', 'cost', 'count', 'quantity', 'amount', 'score', 'rate']
                if any(x in field.lower() for x in positive_fields):
                    issues.append(ValidationIssue(
                        field=field,
                        severity='high',
                        issue_type='implausible_value',
                        explanation=f'Negative value ({value}) found in likely positive field "{field}"',
                        confidence=0.85,
                        suggested_action='Verify if negative values are allowed'
                    ))
        
        is_valid = len([i for i in issues if i.severity in ['high', 'critical']]) == 0
        overall_confidence = sum(i.confidence for i in issues) / len(issues) if issues else 1.0
        
        return SemanticValidationResult(
            record_id=record_id,
            is_valid=is_valid,overall_confidence=overall_confidence,
            issues=issues,
            reasoning=f"Rule-based validation found {len(issues)} potential issues"
        )
    
    def validate_batch(
        self,
        records: List[Dict],
        schema: Dict,
        business_rules: List[str],
        historical_stats: Dict,
        sample_rate: float = 0.05
    ) -> Dict:
        """Validate batch with adaptive sampling.
        
        Args:
            records: List of records to validate
            schema: Schema information
            business_rules: Business rules
            historical_stats: Historical statistics
            sample_rate: Initial sampling rate
            
        Returns:
            Validation summary
        """
        # Initial sample
        sample_size = max(10, int(len(records) * sample_rate))
        sample = random.sample(records, min(sample_size, len(records)))
        
        results = []
        for record in sample:
            result = self.validate_record(record, schema, business_rules, historical_stats)
            results.append(result)
        
        # Calculate error rate
        error_rate = sum(1 for r in results if not r.is_valid) / len(results) if results else 0
        
        # Adaptive sampling - if high error rate, sample more
        if error_rate > 0.02 and len(sample) < len(records):
            additional_sample_size = int(len(records) * 0.15)
            remaining = [r for r in records if r not in sample]
            additional_sample = random.sample(
                remaining,
                min(additional_sample_size, len(remaining))
            )
            
            for record in additional_sample:
                result = self.validate_record(record, schema, business_rules, historical_stats)
                results.append(result)
        
        # Compile report
        high_confidence_issues = [
            r for r in results
            if not r.is_valid and r.overall_confidence > 0.8
        ]
        
        return {
            'total_records': len(records),
            'validated_records': len(results),
            'sample_rate': len(results) / len(records),
            'error_rate': error_rate,
            'high_confidence_issues': len(high_confidence_issues),
            'results': [r.model_dump() for r in results],
            'summary': {
                'valid_records': len([r for r in results if r.is_valid]),
                'invalid_records': len([r for r in results if not r.is_valid]),
                'avg_confidence': sum(r.overall_confidence for r in results) / len(results) if results else 0
            }
        }
