# api/wsgi.py
from app import create_app

# create the Flask app instance for Vercel
app = create_app()
