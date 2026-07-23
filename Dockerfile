# Use official Python lightweight image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install dependencies (curl_cffi needs some base libs in rare cases, but wheels usually suffice)
# We install standard build tools just in case
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libc6-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY vidnest_extractor.py .
COPY app.py .

# Expose the port Render expects
EXPOSE 8000

# Start the FastAPI application via uvicorn
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
