import sys
from pathlib import Path

# Ensure backend root is on the path so 'from app import app' works
sys.path.insert(0, str(Path(__file__).parent.parent))
