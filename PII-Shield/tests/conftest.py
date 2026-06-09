import sys
from os.path import dirname, abspath, join

# Add backend directory to PYTHONPATH dynamically for pytest discovery
backend_path = abspath(join(dirname(dirname(__file__)), 'backend'))
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)
