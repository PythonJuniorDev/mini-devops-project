
# Use the official Python base image
FROM python:3.15-slim

# Update zlib and glibc security packages
RUN apt-get update \
    && apt-get install -y --no-install-recommends zlib1g libc6 \
    && rm -rf /var/lib/apt/lists/*

# Set the working directory inside the container
WORKDIR /app

# Create a directory for persistent database storage
RUN mkdir -p /app/data

# Set the database location inside the Docker container
ENV DATABASE_URL=sqlite:////app/data/tasks.db

# Copy the requirements file
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code
COPY app ./app

# Document the port used by the application
EXPOSE 8000

# Start the FastAPI application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]


# 0.0.0.0 zorgt ervoor dat de API ook buiten de container bereikbaar kan zijn.
# app.main:app verwijst naar het Python-bestand main.py, waarin onze FastAPI-app (app) staat.