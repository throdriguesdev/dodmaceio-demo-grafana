FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY mock_metrics_generator.py .

EXPOSE 9100

CMD ["python", "mock_metrics_generator.py"]
