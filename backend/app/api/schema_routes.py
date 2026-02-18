"""Schema-specific API routes."""
from flask import jsonify
from app.api import api_bp
from app.models import ValidationRun, SchemaSnapshot


@api_bp.route('/schema/<validation_id>', methods=['GET'])
def get_schema_results(validation_id):
    """Get schema validation results for a specific run."""
    validation_run = ValidationRun.query.get(validation_id)
    
    if not validation_run:
        return jsonify({'error': 'Validation run not found'}), 404
    
    # Get schema snapshots
    snapshots = SchemaSnapshot.query.filter_by(
        validation_run_id=validation_id
    ).all()
    
    return jsonify({
        'validation_id': validation_id,
        'schema_results': validation_run.schema_results,
        'snapshots': [snapshot.to_dict() for snapshot in snapshots]
    }), 200


@api_bp.route('/drift/<validation_id>', methods=['GET'])
def get_drift_results(validation_id):
    """Get drift detection results for a specific run."""
    validation_run = ValidationRun.query.get(validation_id)
    
    if not validation_run:
        return jsonify({'error': 'Validation run not found'}), 404
    
    return jsonify({
        'validation_id': validation_id,
        'drift_results': validation_run.drift_results
    }), 200


@api_bp.route('/semantic/<validation_id>', methods=['GET'])
def get_semantic_results(validation_id):
    """Get semantic validation results for a specific run."""
    validation_run = ValidationRun.query.get(validation_id)
    
    if not validation_run:
        return jsonify({'error': 'Validation run not found'}), 404
    
    return jsonify({
        'validation_id': validation_id,
        'semantic_results': validation_run.semantic_results
    }), 200


@api_bp.route('/repair/<validation_id>', methods=['GET'])
def get_repair_results(validation_id):
    """Get auto-repair results for a specific run."""
    validation_run = ValidationRun.query.get(validation_id)
    
    if not validation_run:
        return jsonify({'error': 'Validation run not found'}), 404
    
    return jsonify({
        'validation_id': validation_id,
        'repair_results': validation_run.repair_results
    }), 200


@api_bp.route('/quality/<validation_id>', methods=['GET'])
def get_quality_results(validation_id):
    """Get quality score results for a specific run."""
    validation_run = ValidationRun.query.get(validation_id)
    
    if not validation_run:
        return jsonify({'error': 'Validation run not found'}), 404
    
    return jsonify({
        'validation_id': validation_id,
        'quality_results': validation_run.quality_results,
        'quality_score': validation_run.quality_score
    }), 200
