FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml .
RUN pip install --no-cache-dir -e .

COPY src ./src
COPY main.py .

ENV PYTHONUNBUFFERED=1

CMD ["python", "-m", "main"]
