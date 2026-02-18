"""Application configuration management."""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
basedir = Path(__file__).parent
load_dotenv(basedir / '.env')


class Config:
    """Base configuration."""
    
    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///dataguard.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,
        'pool_recycle': 300,
    }
    
    # Redis
    REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
    
    # OpenAI
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4')
    
    # Celery
    CELERY_BROKER_URL = os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/0')
    CELERY_RESULT_BACKEND = os.getenv('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0')
    
    # Upload settings
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_UPLOAD_SIZE', 100)) * 1024 * 1024  # Convert to bytes
    UPLOAD_FOLDER = basedir / 'uploads'
    ALLOWED_EXTENSIONS = {'csv', 'json', 'xlsx', 'parquet'}
    
    # Validation settings
    VALIDATION_TIMEOUT = int(os.getenv('VALIDATION_TIMEOUT', 300))
    
    # LLM Cache settings
    LLM_CACHE_TTL = int(os.getenv('LLM_CACHE_TTL', 86400))
    
    # Drift Detection settings
    SPC_SIGMA_THRESHOLD = float(os.getenv('SPC_SIGMA_THRESHOLD', 3.0))
    DRIFT_P_VALUE_THRESHOLD = float(os.getenv('DRIFT_P_VALUE_THRESHOLD', 0.05))
    ANOMALY_CONTAMINATION = float(os.getenv('ANOMALY_CONTAMINATION', 0.1))
    
    # Semantic Validation settings
    SEMANTIC_SAMPLE_RATE = float(os.getenv('SEMANTIC_SAMPLE_RATE', 0.05))
    SEMANTIC_HIGH_ERROR_THRESHOLD = float(os.getenv('SEMANTIC_HIGH_ERROR_THRESHOLD', 0.02))
    SEMANTIC_CONFIDENCE_THRESHOLD = float(os.getenv('SEMANTIC_CONFIDENCE_THRESHOLD', 0.8))
    
    # Auto-Repair settings
    KNN_N_NEIGHBORS = int(os.getenv('KNN_N_NEIGHBORS', 5))
    REPAIR_CONFIDENCE_THRESHOLD = float(os.getenv('REPAIR_CONFIDENCE_THRESHOLD', 0.7))
    
    # CORS
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', 'http://localhost:5173').split(',')


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False
    TESTING = False


class TestingConfig(Config):
    """Testing configuration."""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    

config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
