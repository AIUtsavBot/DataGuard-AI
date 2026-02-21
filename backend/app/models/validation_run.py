"""Validation run database model."""
from datetime import datetime
from enum import Enum
import uuid
from app import db


class ValidationStatus(str, Enum):
    """Validation run status."""
    PENDING = 'pending'
    RUNNING = 'running'
    COMPLETED = 'completed'
    FAILED = 'failed'


class ValidationRun(db.Model):
    """Validation run model."""
    
    __tablename__ = 'validation_runs'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    dataset_name = db.Column(db.String(255), nullable=False)
    upload_timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    total_records = db.Column(db.Integer, nullable=False, default=0)
    status = db.Column(db.Enum(ValidationStatus), nullable=False, default=ValidationStatus.PENDING)
    overall_passed = db.Column(db.Boolean, default=None)
    quality_score = db.Column(db.Float, default=None)
    
    # Agent results (stored as JSON)
    schema_results = db.Column(db.JSON, default=dict)
    drift_results = db.Column(db.JSON, default=dict)
    semantic_results = db.Column(db.JSON, default=dict)
    repair_results = db.Column(db.JSON, default=dict)
    quality_results = db.Column(db.JSON, default=dict)
    
    # File paths
    original_file_path = db.Column(db.String(500))
    repaired_file_path = db.Column(db.String(500))
    
    # Timestamps
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Drift Baseline Management
    is_baseline = db.Column(db.Boolean, default=False)
    schema_signature = db.Column(db.String(500), index=True)  # Hash of sorted column names
    
    # Relationships
    schema_snapshots = db.relationship('SchemaSnapshot', backref='validation_run', lazy=True, cascade='all, delete-orphan')
    alerts = db.relationship('Alert', backref='validation_run', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'dataset_name': self.dataset_name,
            'upload_timestamp': self.upload_timestamp.isoformat() if self.upload_timestamp else None,
            'total_records': self.total_records,
            'status': self.status.value if self.status else None,
            'overall_passed': self.overall_passed,
            'quality_score': self.quality_score,
            'schema_results': self.schema_results,
            'drift_results': self.drift_results,
            'semantic_results': self.semantic_results,
            'repair_results': self.repair_results,
            'quality_results': self.quality_results,
            'repaired_file_path': self.repaired_file_path,
            'is_baseline': self.is_baseline,
            'schema_signature': self.schema_signature,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<ValidationRun {self.id} - {self.dataset_name}>'
