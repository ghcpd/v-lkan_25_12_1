# Use official Python runtime as base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Copy requirements file
COPY requirements.txt .

# Install dependencies (currently none required, but keeping for extensibility)
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY conflict_analyzer.py .
COPY test_conflict_analyzer.py .

# Create directories for input/output
RUN mkdir -p /app/data /app/output

# Default command (can be overridden)
CMD ["python", "conflict_analyzer.py", "--help"]

# Example usage:
# Build: docker build -t conflict-analyzer .
# Run: docker run -v $(pwd)/data:/app/data -v $(pwd)/output:/app/output conflict-analyzer python conflict_analyzer.py /app/data/tickets_label.jsonl --output /app/output/results.jsonl
# Test: docker run conflict-analyzer python test_conflict_analyzer.py
