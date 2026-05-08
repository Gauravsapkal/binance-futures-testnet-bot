FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "cli.py", "--symbol", "BTCUSDT", "--side", "BUY", "--type", "MARKET", "--quantity", "0.001", "--dry-run"]
