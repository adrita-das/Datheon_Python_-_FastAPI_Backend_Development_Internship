FROM python:3.12-slim  AS builder
WORKDIR /build 
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.12-slim
RUN useradd --create-home appuser \
    && mkdir /data \
    && chown appuser /data

WORKDIR /app
COPY --from=builder /install /usr/local
COPY src/ ./src/
ENV DATABASE_URL=sqlite+aiosqlite:////data/app.db
USER appuser
EXPOSE 8000
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]





