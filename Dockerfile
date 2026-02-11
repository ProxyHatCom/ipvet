FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml .
COPY ipvet/ ipvet/

RUN pip install --no-cache-dir .

RUN useradd --create-home appuser
USER appuser

ENTRYPOINT ["ipvet"]
