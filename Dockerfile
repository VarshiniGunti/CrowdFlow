# --- Stage 1: Build Frontend ---
FROM node:20-slim AS frontend-builder
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

# --- Stage 2: Build Backend & Serve ---
FROM python:3.11-slim
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy backend files and install
COPY backend/*.py backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy static frontend files (if frontend serves via flask)
COPY --from=frontend-builder /app/frontend/dist ./static

# Expose port (Cloud Run uses 8080 by default)
ENV PORT 8080
EXPOSE 8080

# Command to run the application
# We use exec to ensure signals are handled correctly
CMD exec gunicorn --bind :$PORT --workers 1 --threads 8 --timeout 0 api:app
