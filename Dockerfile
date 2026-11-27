FROM python:3.11-slim

RUN groupadd -r sentinel && useradd -r -g sentinel sentinel

WORKDIR /app

COPY requirements-api.txt .
RUN pip install --no-cache-dir -r requirements-api.txt

COPY api.py .

USER sentinel

EXPOSE 8000

HEALTHCHECK --interval=5s --timeout=5s --start-period=5s --retries=10 \
  CMD ["python", "-c", "from urllib.request import urlopen; urlopen('http://127.0.0.1:8000/', timeout=4).close()"]

CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
