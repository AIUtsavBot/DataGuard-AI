"""API blueprint package."""
from flask import Blueprint

api_bp = Blueprint('api', __name__)

# Import routes to register them
from app.api import validation_routes, schema_routes, upload_routes

__all__ = ['api_bp']
