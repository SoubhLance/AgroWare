FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PORT=8000

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY predict.py predict_with_remedies.py disease_remedies_in.json ./
COPY data_output ./data_output
COPY weights ./weights
COPY app ./app

RUN useradd --create-home agroware
USER agroware
EXPOSE 8000
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT}"]
