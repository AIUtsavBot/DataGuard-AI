"""Schema snapshot database model."""
from datetime import datetime
import uuid
from app import db


class SchemaSnapshot(db.Model):
    """Schema snapshot model."""
    
    __tablename__ = 'schema_snapshots'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    validation_run_id = db.Column(db.String(36), db.ForeignKey('validation_runs.id'), nullable=False)
    
    # Schema information
    schema_json = db.Column(db.JSON, nullable=False)
    detected_issues = db.Column(db.JSON, default=list)
    
    # Metadata
    column_count = db.Column(db.Integer)
    has_breaking_changes = db.Column(db.Boolean, default=False)
    
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'validation_run_id': self.validation_run_id,
            'schema_json': self.schema_json,
            'detected_issues': self.detected_issues,
            'column_count': self.column_count,
            'has_breaking_changes': self.has_breaking_changes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<SchemaSnapshot {self.id}>'
