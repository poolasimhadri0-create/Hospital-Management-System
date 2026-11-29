import sys
import os

# Add project root to sys.path so 'backend' package is always resolvable
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from backend.main import app

# AWS Elastic Beanstalk Python platform expects a callable named 'application'
application = app

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 5000))
    uvicorn.run("application:app", host="0.0.0.0", port=port)
