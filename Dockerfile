FROM python:3.10-slim
WORKDIR /app
COPY . /app
RUN pip install --upgrade pip && pip install -r requirements.txt
CMD ["python", "-m", "conflict_detector.cli", "-i", "tickets_label.jsonl", "-o", "conflicts_output.jsonl"]
