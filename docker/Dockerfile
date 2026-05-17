FROM mcr.microsoft.com/playwright/python:v1.59.0-jammy

WORKDIR /app

# Install system dependencies if any extra are needed
RUN apt-get update && apt-get install -y \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application
COPY . .

# Environment variables
ENV PYTHONUNBUFFERED=1

CMD ["python", "main.py"]
