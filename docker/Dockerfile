# Cassie - Child-safe AI companion
# Multi-stage build for lean runtime image

FROM python:3.12-slim AS builder

WORKDIR /build

RUN pip install --no-cache-dir build

COPY pyproject.toml ./
COPY README.md ./
COPY src/ ./src/

RUN python -m build --wheel

FROM python:3.12-slim

RUN useradd --create-home --shell /bin/bash cassie

WORKDIR /app

COPY --from=builder /build/dist/*.whl /tmp/
RUN pip install --no-cache-dir /tmp/*.whl && rm /tmp/*.whl

RUN mkdir -p /app/data/notes && chown -R cassie:cassie /app

USER cassie

ENV NOTES_PATH=/app/data/notes
ENV PERSONA_PATH=/app/data

EXPOSE 8000

CMD ["uvicorn", "cassie.main:app", "--host", "0.0.0.0", "--port", "8000"]
