FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create output directory
RUN mkdir -p /app/output

# Default command
CMD ["python", "analyze_conflicts.py", "--input", "tickets_label.jsonl", "--output", "output/conflicts_analysis.jsonl", "--report", "output/analysis_report.json"]
