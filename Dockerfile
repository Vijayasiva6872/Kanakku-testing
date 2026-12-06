# 1. Small official Python image (Debian slim)
FROM python:3.12-slim

# 2. Python settings: no .pyc files, print logs immediately
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# 3. All app files live in /app inside the container
WORKDIR /app

# 4. Install Python packages first (cached when only code changes)
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# 5. Copy the application code
COPY . .

# 6. Run as a normal user, not root (safer)
RUN useradd --create-home --uid 1000 appuser && chown -R appuser:appuser /app
USER appuser

# 7. The app listens on port 5000
EXPOSE 5000

# 8. Docker checks /health every 30s and marks the container unhealthy if it fails
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=4).status == 200 else 1)"

# 9. Start Gunicorn (production server): 2 workers, logs to the console
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--timeout", "60", \
     "--access-logfile", "-", "--error-logfile", "-", "wsgi:app"]
