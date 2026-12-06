"""Entry point for Gunicorn in production (Docker):  gunicorn wsgi:app
Settings come from environment variables passed to the container."""
from app import create_app

app = create_app()
