import pytest
import pandas as pd
import numpy as np
from app import create_app, db
from app.models import ValidationRun, SchemaSnapshot, Alert

@pytest.fixture
def app():
    """Create and configure a new app instance for each test."""
    app = create_app()
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
    })

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()

@pytest.fixture
def runner(app):
    """A test runner for the app's click commands."""
    return app.test_cli_runner()

@pytest.fixture
def clean_df():
    """Create a clean dataframe for testing."""
    data = {
        'id': [1, 2, 3, 4, 5],
        'name': ['Alice', 'Bob', 'Charlie', 'David', 'Eve'],
        'age': [25, 30, 35, 40, 45],
        'salary': [50000.0, 60000.0, 70000.0, 80000.0, 90000.0],
        'email': ['alice@example.com', 'bob@example.com', 'charlie@example.com', 'david@example.com', 'eve@example.com']
    }
    return pd.DataFrame(data)

@pytest.fixture
def dirty_df():
    """Create a dirty dataframe with various issues."""
    data = {
        'id': [1, 2, 3, 4, 5],
        'name': ['Alice', 'Bob', None, 'David', 'Eve'],  # Missing value
        'age': [25, 200, 35, 40, 45],  # Outlier
        'salary': [50000.0, 60000.0, 70000.0, 'invalid', 90000.0],  # Type mismatch
        'email': ['alice@example.com', 'bob.example.com', 'charlie@example.com', 'david@example.com', 'eve@example.com']  # Invalid email
    }
    return pd.DataFrame(data)

@pytest.fixture
def baseline_schema():
    """Create a baseline schema definition."""
    return {
        'columns': {
            'id': {'dtype': 'int64', 'nullable': False},
            'name': {'dtype': 'object', 'nullable': False},
            'age': {'dtype': 'int64', 'nullable': False, 'min': 0, 'max': 120},
            'salary': {'dtype': 'float64', 'nullable': False},
            'email': {'dtype': 'object', 'nullable': False}
        },
        'row_count': 5,
        'column_count': 5
    }
