import os
import sys
import subprocess

# Add current directory to system path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def handler(request, response):
    try:
        # Command to run streamlit headlessly on port 8501
        cmd = ["streamlit", "run", "app.py", "--server.port", "8501", "--server.headless", "true"]
        subprocess.Popen(cmd)
        return {"statusCode": 200, "body": "Streamlit serverless bootstrap initiated."}
    except Exception as e:
        return {"statusCode": 500, "body": f"Failed to bootstrap: {str(e)}"}
