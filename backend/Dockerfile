FROM python:3.11-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
COPY requirements.txt requirements-extras.txt ./
# Set INSTALL_EXTRAS=0 on small servers to skip ChromaDB/Supabase/Twilio
ARG INSTALL_EXTRAS=1
RUN pip install -r requirements.txt && if [ "$INSTALL_EXTRAS" = "1" ]; then pip install -r requirements-extras.txt; fi
COPY . .
RUN python scripts/download_fonts.py || true
EXPOSE 8000
# One worker on purpose: bail jobs are kept in memory
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1"]
