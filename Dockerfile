FROM python:3.11-slim

# Instala o Tesseract OCR (necessário para ler o captcha)
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-por \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY bid_corinthians_telegram.py .

# Cria pasta para histórico persistente
RUN mkdir -p /data

CMD ["python", "bid_corinthians_telegram.py"]
