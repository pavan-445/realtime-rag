# Minimal container for the FastAPI backend, deployed to Cloud Run.
FROM python:3.12-slim

WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ ./backend/

# Cloud Run provides the port via $PORT.
ENV PORT=8080
EXPOSE 8080
CMD exec uvicorn backend.app:app --host 0.0.0.0 --port ${PORT}
