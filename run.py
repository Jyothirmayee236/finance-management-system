"""
Application entry point
Run this file to start the Flask server
"""
from app import create_app

app = create_app()

if __name__ == '__main__':
    # Debug=True for development (auto-reload on code changes)
    app.run(debug=True, host='0.0.0.0', port=5000)