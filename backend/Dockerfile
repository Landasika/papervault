FROM python:3.11-slim

WORKDIR /app

ENV PYTHONPATH=/app

COPY requirements.txt .
RUN pip install --no-cache-dir -i https://mirrors.aliyun.com/pypi/simple -r requirements.txt

COPY app ./app
COPY tests ./tests
COPY pytest.ini ./pytest.ini
COPY alembic.ini ./alembic.ini
COPY alembic ./alembic

CMD ["sh", "-c", "alembic upgrade head || alembic stamp head; uvicorn app.main:app --host 0.0.0.0 --port 8000"]
