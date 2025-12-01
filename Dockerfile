FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN pip install --no-cache-dir -e .

# Default command runs tests; override with `docker run ... python -m label_conflict.cli ...`
CMD ["pytest", "-q"]
