FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 SD1_DATABASE=/data/chat.sqlite3
WORKDIR /app

COPY production/requirements*.txt /tmp/
RUN pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu "torch>=2.9,<3" \
    && pip install --no-cache-dir -r /tmp/requirements.txt -r /tmp/requirements-inference.txt \
    && useradd --system --uid 10001 --no-create-home chat \
    && install -d -m 0700 -o chat -g chat /data /backups

COPY production /app/production
COPY legal_rag /app/legal_rag
COPY reports /app/reports
COPY ["System Design/sd1.py", "/app/System Design/sd1.py"]
COPY scripts/run_laya_router.py scripts/evaluate_laya.py /app/scripts/

USER chat
EXPOSE 8000
CMD ["uvicorn", "production.app:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000", "--workers", "1", "--limit-concurrency", "160", "--no-access-log", "--timeout-graceful-shutdown", "30"]
