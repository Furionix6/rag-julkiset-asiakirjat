FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .

# The index is built with rag-ingest and mounted at runtime: -v ./index:/app/index
ENV INDEX_DIR=/app/index
EXPOSE 8000
CMD ["uvicorn", "rag_docs.api:app", "--host", "0.0.0.0", "--port", "8000"]
