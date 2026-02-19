"""File upload API routes."""
import os
from flask import request, jsonify, current_app
from werkzeug.utils import secure_filename
from app.api import api_bp
from app import db
from app.models import ValidationRun, ValidationStatus
from app.services.validation_orchestrator import run_validation
import pandas as pd


def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']


@api_bp.route('/upload', methods=['POST'])
def upload_file():
    """Upload a dataset file and automatically run validation.
    
    Expected: multipart/form-data with 'file' field
    Returns: validation_run_id, results, and status
    """
    if 'file' not in request.files:
        return jsonify({'error': 'No file part in request'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({
            'error': f'File type not allowed. Allowed types: {current_app.config["ALLOWED_EXTENSIONS"]}'
        }), 400
    
    try:
        # Secure the filename
        filename = secure_filename(file.filename)
        
        # Save the file
        upload_folder = current_app.config['UPLOAD_FOLDER']
        os.makedirs(upload_folder, exist_ok=True)
        
        file_path = os.path.join(upload_folder, filename)
        file.save(file_path)
        
        # Read file to get record count
        file_ext = filename.rsplit('.', 1)[1].lower()
        
        if file_ext == 'csv':
            df = pd.read_csv(file_path)
        elif file_ext == 'json':
            df = pd.read_json(file_path)
        elif file_ext == 'xlsx':
            df = pd.read_excel(file_path)
        elif file_ext == 'parquet':
            df = pd.read_parquet(file_path)
        else:
            return jsonify({'error': 'Unsupported file type'}), 400
        
        # Create validation run record
        validation_run = ValidationRun(
            dataset_name=filename,
            total_records=len(df),
            status=ValidationStatus.PENDING,
            original_file_path=file_path
        )
        
        db.session.add(validation_run)
        db.session.commit()
        
        # Auto-trigger validation pipeline
        try:
            validation_run.status = ValidationStatus.RUNNING
            db.session.commit()
            
            result = run_validation(validation_run)
            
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
                'dataset_name': validation_run.dataset_name,
                'total_records': validation_run.total_records,
                'status': 'completed',
                'quality_score': validation_run.quality_score,
                'message': 'File uploaded and validated successfully'
            }), 201
            
        except Exception as val_error:
            validation_run.status = ValidationStatus.FAILED
            db.session.commit()
            # Still return 201 since file was uploaded, but note validation failed
            return jsonify({
                'validation_id': validation_run.id,
                'dataset_name': validation_run.dataset_name,
                'total_records': validation_run.total_records,
                'status': 'failed',
                'message': f'File uploaded but validation failed: {str(val_error)}'
            }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Upload failed: {str(e)}'}), 500


@api_bp.route('/upload/<validation_id>', methods=['GET'])
def get_upload_info(validation_id):
    """Get information about an uploaded file."""
    validation_run = ValidationRun.query.get(validation_id)
    
    if not validation_run:
        return jsonify({'error': 'Validation run not found'}), 404
    
    return jsonify(validation_run.to_dict()), 200
