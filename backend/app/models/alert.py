"""Alert database model."""
from datetime import datetime
from enum import Enum
import uuid
from app import db


class AgentType(str, Enum):
    """Agent types."""
    SCHEMA = 'schema'
    DRIFT = 'drift'
    SEMANTIC = 'semantic'
    REPAIR = 'repair'
    QUALITY = 'quality'
    RECONCILER = 'reconciler'


class Severity(str, Enum):
    """Alert severity levels."""
    LOW = 'low'
    MEDIUM = 'medium'
    HIGH = 'high'
    CRITICAL = 'critical'


class Alert(db.Model):
    """Alert model."""
    
    __tablename__ = 'alerts'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    validation_run_id = db.Column(db.String(36), db.ForeignKey('validation_runs.id'), nullable=False)
    
    # Alert information
    agent_type = db.Column(db.Enum(AgentType), nullable=False)
    severity = db.Column(db.Enum(Severity), nullable=False)
    column_name = db.Column(db.String(255))
    alert_type = db.Column(db.String(100), nullable=False)
    message = db.Column(db.Text, nullable=False)
    
    # Additional details
    details = db.Column(db.JSON, default=dict)
    recommended_action = db.Column(db.Text)
    
    # Resolution
    is_resolved = db.Column(db.Boolean, default=False)
    resolved_at = db.Column(db.DateTime)
    resolution_notes = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'validation_run_id': self.validation_run_id,
            'agent_type': self.agent_type.value if self.agent_type else None,
            'severity': self.severity.value if self.severity else None,
            'column_name': self.column_name,
            'alert_type': self.alert_type,
            'message': self.message,
            'details': self.details,
            'recommended_action': self.recommended_action,
            'is_resolved': self.is_resolved,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None,
            'resolution_notes': self.resolution_notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<Alert {self.id} - {self.agent_type.value} - {self.severity.value}>'
