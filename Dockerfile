# Use the official Python base image
FROM python:3.12-slim

# Apply available updates to installed Debian packages
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && apt-get install -y --no-install-recommends zlib1g libc6 \
    && rm -rf /var/lib/apt/lists/*
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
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


# 0.0.0.0 allows the API to be accessible from outside the container.
# app.main:app refers to the Python file main.py, which contains our FastAPI application (app).