"""Validation API routes."""
from flask import request, jsonify, current_app
from app.api import api_bp
from app import db
from app.models import ValidationRun, ValidationStatus, Alert
from app.services.validation_orchestrator import run_validation
import pandas as pd


@api_bp.route('/validate/<validation_id>', methods=['POST'])
def start_validation(validation_id):
    """Start validation process for an uploaded dataset.
    
    Args:
        validation_id: ID of the validation run
        
    Body (optional):
        - baseline_file: Path to baseline dataset for comparison
        - config: Custom configuration for agents
    """
    validation_run = ValidationRun.query.get(validation_id)
    
    if not validation_run:
        return jsonify({'error': 'Validation run not found'}), 404
    
    if validation_run.status == ValidationStatus.RUNNING:
        return jsonify({'error': 'Validation already in progress'}), 400
    
    try:
        # Update status to running
        validation_run.status = ValidationStatus.RUNNING
        db.session.commit()
        
        # Get configuration from request
        config = request.json.get('config', {}) if request.json else {}
        baseline_path = request.json.get('baseline_file') if request.json else None
        
        # Run validation (this will be async in production)
        result = run_validation(validation_run, baseline_path, config)
        
        # Update validation run with results
        validation_run.status = ValidationStatus.COMPLETED
        validation_run.overall_passed = result.get('overall_passed', False)
        validation_run.quality_score = result.get('quality_score')
        validation_run.schema_results = result.get('schema', {})
        validation_run.drift_results = result.get('drift', {})
        validation_run.semantic_results = result.get('semantic', {})
        validation_run.repair_results = result.get('repair', {})
        validation_run.quality_results = result.get('quality', {})
        
        db.session.commit()
        
        return jsonify({
            'validation_id': validation_run.id,
            'status': 'completed',
            'message': 'Validation completed successfully',
            'results': result
        }), 200
        
    except Exception as e:
        validation_run.status = ValidationStatus.FAILED
        db.session.commit()
        return jsonify({'error': f'Validation failed: {str(e)}'}), 500


@api_bp.route('/validate/<validation_id>', methods=['GET'])
def get_validation_results(validation_id):
    """Get validation results for a specific run."""
    validation_run = ValidationRun.query.get(validation_id)
    
    if not validation_run:
        return jsonify({'error': 'Validation run not found'}), 404
    
    # Get associated alerts
    alerts = Alert.query.filter_by(validation_run_id=validation_id).all()
    
    result = validation_run.to_dict()
    result['alerts'] = [alert.to_dict() for alert in alerts]
    
    return jsonify(result), 200


@api_bp.route('/validate', methods=['GET'])
def list_validations():
    """List all validation runs."""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = ValidationRun.query.order_by(
        ValidationRun.created_at.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'validations': [v.to_dict() for v in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200


@api_bp.route('/validate/<validation_id>', methods=['DELETE'])
def delete_validation(validation_id):
    """Delete a validation run and associated data."""
    validation_run = ValidationRun.query.get(validation_id)
    
    if not validation_run:
        return jsonify({'error': 'Validation run not found'}), 404
    
    try:
        # Delete associated files
        import os
        if validation_run.original_file_path and os.path.exists(validation_run.original_file_path):
            os.remove(validation_run.original_file_path)
        
        if validation_run.repaired_file_path and os.path.exists(validation_run.repaired_file_path):
            os.remove(validation_run.repaired_file_path)
        
        # Delete database record (cascades to alerts and snapshots)
        db.session.delete(validation_run)
        db.session.commit()
        
        return jsonify({'message': 'Validation run deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Delete failed: {str(e)}'}), 500
