FROM python:3.12-slim

WORKDIR /app

COPY reservation-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY reservation-service/app ./app
COPY shared ./shared

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
