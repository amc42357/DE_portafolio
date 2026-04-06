FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY print_consumer.py .
ENTRYPOINT ["python", "/app/print_consumer.py"]
