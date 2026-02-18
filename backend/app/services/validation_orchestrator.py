"""Validation orchestrator - coordinates all agents."""
from typing import Dict, Optional
import pandas as pd
from flask import current_app
from app.agents.schema_guardian import SchemaGuardianAgent
from app.agents.drift_detector import DriftDetectorAgent
from app.agents.semantic_validator import SemanticValidatorAgent
from app.agents.auto_repair import AutoRepairAgent
from app.agents.quality_scorer import QualityScorerAgent
from app.models import ValidationRun, SchemaSnapshot, Alert, AgentType, Severity
from app import db
import os


def run_validation(
    validation_run: ValidationRun,
    baseline_path: Optional[str] = None,
    config: Optional[Dict] = None
) -> Dict:
    """Run complete validation workflow with all agents.
    
    Args:
        validation_run: ValidationRun database object
        baseline_path: Path to baseline dataset for comparison
        config: Custom configuration for agents
        
    Returns:
        Dictionary with all validation results
    """
    config = config or {}
    
    # Load current dataset
    current_df = load_dataset(validation_run.original_file_path)
    
    # Load baseline if provided
    baseline_df = None
    baseline_schema = None
    
    if baseline_path and os.path.exists(baseline_path):
        baseline_df = load_dataset(baseline_path)
        
        # Infer baseline schema
        schema_guardian_baseline = SchemaGuardianAgent()
        baseline_schema = schema_guardian_baseline.infer_schema(baseline_df)
    
    # Initialize all agents
    schema_guardian = SchemaGuardianAgent(baseline_schema=baseline_schema)
    
    drift_detector = None
    if baseline_df is not None:
        drift_config = {
            'spc_sigma_threshold': current_app.config.get('SPC_SIGMA_THRESHOLD', 3.0),
            'drift_p_value_threshold': current_app.config.get('DRIFT_P_VALUE_THRESHOLD', 0.05),
            'anomaly_contamination': current_app.config.get('ANOMALY_CONTAMINATION', 0.1)
        }
        drift_detector = DriftDetectorAgent(baseline_df, config=drift_config)
    
    # Get OpenAI API key from config
    openai_key = current_app.config.get('OPENAI_API_KEY', '')
    use_llm = bool(openai_key and openai_key.startswith('sk-') and len(openai_key) > 20)
    
    semantic_validator = SemanticValidatorAgent(
        domain=config.get('domain', 'general'),
        api_key=openai_key,
        use_llm=use_llm
    )
    
    auto_repair = AutoRepairAgent(
        baseline_data=baseline_df,
        config={
            'knn_n_neighbors': current_app.config.get('KNN_N_NEIGHBORS', 5)
        }
    )
    
    quality_scorer = QualityScorerAgent(config=config.get('quality_weights', {}))
    
    # Results container
    results = {
        'overall_passed': True,
        'agents_run': []
    }
    
    # 1. Schema Guardian
    try:
        schema_report = schema_guardian.validate_schema(current_df, baseline_schema)
        results['schema'] = schema_report.model_dump()
        results['agents_run'].append('schema')
        
        # Save schema snapshot
        snapshot = SchemaSnapshot(
            validation_run_id=validation_run.id,
            schema_json=schema_report.schema,
            detected_issues=schema_report.issues,
            column_count=len(current_df.columns),
            has_breaking_changes=any(
                issue['severity'] == 'critical' for issue in schema_report.issues
            )
        )
        db.session.add(snapshot)
        
        # Create alerts for schema issues
        for issue in schema_report.issues:
            alert = Alert(
                validation_run_id=validation_run.id,
                agent_type=AgentType.SCHEMA,
                severity=Severity[issue['severity'].upper()],
                column_name=issue.get('column'),
                alert_type=issue['type'],
                message=issue['message'],
                details=issue.get('details', {}),
                recommended_action=issue.get('recommended_action', '')
            )
            db.session.add(alert)
        
        if not schema_report.passed:
            results['overall_passed'] = False
            
    except Exception as e:
        results['schema'] = {'error': str(e)}
    
    # 2. Drift Detector
    if drift_detector:
        try:
            drift_results = drift_detector.detect_drift(current_df)
            results['drift'] = drift_results
            results['agents_run'].append('drift')
            
            # Create alerts for drift
            for alert_data in drift_results.get('alerts', []):
                alert = Alert(
                    validation_run_id=validation_run.id,
                    agent_type=AgentType.DRIFT,
                    severity=Severity[alert_data['severity'].upper()],
                    column_name=alert_data['column'],
                    alert_type=alert_data['drift_type'],
                    message=f"Drift detected: {alert_data['drift_type']}",
                    details=alert_data.get('details', {}),
                    recommended_action=alert_data.get('recommended_action', '')
                )
                db.session.add(alert)
            
            if drift_results['drift_detected']:
                results['overall_passed'] = False
                
        except Exception as e:
            results['drift'] = {'error': str(e)}
    else:
        results['drift'] = {'message': 'No baseline provided, drift detection skipped'}
    
    # 3. Semantic Validator
    try:
        # Prepare data for semantic validation
        records = current_df.to_dict('records')
        schema_info = schema_guardian.infer_schema(current_df)
        business_rules = config.get('business_rules', [
            'All fields should contain reasonable values',
            'No placeholder or test data'
        ])
        historical_stats = schema_info  # Use inferred schema as stats
        
        semantic_results = semantic_validator.validate_batch(
            records=records[:1000],  # Limit for performance
            schema=schema_info,
            business_rules=business_rules,
            historical_stats=historical_stats,
            sample_rate=current_app.config.get('SEMANTIC_SAMPLE_RATE', 0.05)
        )
        
        results['semantic'] = semantic_results
        results['agents_run'].append('semantic')
        
        # Create alerts for high-confidence semantic issues
        for result in semantic_results.get('results', []):
            if not result.get('is_valid') and result.get('overall_confidence', 0) > 0.8:
                for issue in result.get('issues', []):
                    alert = Alert(
                        validation_run_id=validation_run.id,
                        agent_type=AgentType.SEMANTIC,
                        severity=Severity[issue['severity'].upper()],
                        column_name=issue['field'],
                        alert_type=issue['issue_type'],
                        message=issue['explanation'],
                        details={'confidence': issue['confidence']},
                        recommended_action=issue['suggested_action']
                    )
                    db.session.add(alert)
        
        if semantic_results.get('error_rate', 0) > 0.05:  # >5% error rate
            results['overall_passed'] = False
            
    except Exception as e:
        results['semantic'] = {'error': str(e)}
    
    # 4. Auto-Repair
    try:
        repair_threshold = current_app.config.get('REPAIR_CONFIDENCE_THRESHOLD', 0.7)
        repair_results = auto_repair.repair_dataset(current_df, min_confidence=repair_threshold)
        
        # Save repaired dataset
        if repair_results['total_repairs'] > 0:
            repaired_df = repair_results['repaired_data']
            repaired_path = validation_run.original_file_path.replace('.csv', '_repaired.csv')
            repaired_df.to_csv(repaired_path, index=False)
            validation_run.repaired_file_path = repaired_path
        
        # Remove the DataFrame from results (not JSON serializable)
        repair_results_clean = {k: v for k, v in repair_results.items() if k != 'repaired_data'}
        results['repair'] = repair_results_clean
        results['agents_run'].append('repair')
        
        # Create alerts for repairs
        for repair in repair_results.get('repairs', [])[:100]:  # Limit to 100
            alert = Alert(
                validation_run_id=validation_run.id,
                agent_type=AgentType.REPAIR,
                severity=Severity.MEDIUM,
                column_name=repair['column'],
                alert_type=repair['repair_type'],
                message=repair['reasoning'],
                details={
                    'original_value': repair['original_value'],
                    'repaired_value': repair['repaired_value'],
                    'confidence': repair['confidence']
                },
                recommended_action='Review and approve repair'
            )
            db.session.add(alert)
            
    except Exception as e:
        results['repair'] = {'error': str(e)}
    
    # 5. Quality Scorer
    try:
        quality_results = quality_scorer.calculate_overall_quality(current_df, baseline_schema)
        results['quality'] = quality_results
        results['quality_score'] = quality_results['overall_score']
        results['agents_run'].append('quality')
        
        # Create alert for low quality score
        if quality_results['overall_score'] < 70:
            alert = Alert(
                validation_run_id=validation_run.id,
                agent_type=AgentType.QUALITY,
                severity=Severity.HIGH if quality_results['overall_score'] < 50 else Severity.MEDIUM,
                column_name=None,
                alert_type='low_quality_score',
                message=f"Overall quality score is {quality_results['grade']} ({quality_results['overall_score']:.1f})",
                details=quality_results['summary'],
                recommended_action='; '.join(quality_results['recommendations'])
            )
            db.session.add(alert)
            results['overall_passed'] = False
            
    except Exception as e:
        results['quality'] = {'error': str(e)}
        results['quality_score'] = 0
    
    # Commit all database changes
    db.session.commit()
    
    return results


def load_dataset(file_path: str) -> pd.DataFrame:
    """Load dataset from file.
    
    Args:
        file_path: Path to dataset file
        
    Returns:
        Pandas DataFrame
    """
    file_ext = file_path.rsplit('.', 1)[1].lower() if '.' in file_path else ''
    
    if file_ext == 'csv':
        return pd.read_csv(file_path)
    elif file_ext == 'json':
        return pd.read_json(file_path)
    elif file_ext == 'xlsx':
        return pd.read_excel(file_path)
    elif file_ext == 'parquet':
        return pd.read_parquet(file_path)
    else:
        raise ValueError(f'Unsupported file type: {file_ext}')
