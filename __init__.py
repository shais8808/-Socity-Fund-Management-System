# backend/__init__.py
# This makes 'backend' a Python package

# Import common items for easy access
from .database import init_db, get_db, add_sample_data, DB_PATH
from .models import House, Payment