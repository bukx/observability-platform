FROM python:3.11-slim
WORKDIR /app
COPY app/src/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/src/ ./src/
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=5s \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"]
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
