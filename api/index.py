"""
Vercel serverless function entry point
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from serverless_http import serverless
    from app import app
    
    # Create serverless handler
    handler = serverless(app)
except ImportError:
    # Fallback if serverless_http is not available
    from app import app as handler
