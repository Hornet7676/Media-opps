# Journopulse 24h
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src ./src
COPY .env.example ./
RUN mkdir -p output

CMD ["python", "-m", "src.main"]
