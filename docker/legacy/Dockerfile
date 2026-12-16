FROM ubuntu:22.04

LABEL name="Cangjie_Sandbox"
LABEL version="1.0"
LABEL description="A sandbox environment for Cangjie evaluation, support HumanEval and ClassEval"

RUN apt-get update && apt-get install -y \
    build-essential \
    python3 \
    python3-venv \
    python3-dev \
    zsh \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /workspace

ENV PATH="/opt/venv/bin:${PATH}"
COPY sandbox/requirements.txt ./
RUN python3 -m venv /opt/venv \
    && python3 -m pip install --no-cache-dir -r requirements.txt

COPY docker/legacy/linux_x86_64_llvm/ ./sandbox/linux_x86_64_llvm/
COPY docker/legacy/cangjie/ ./sandbox/cangjie/
COPY datasets/*_Cangjie.jsonl ./datasets/
COPY sandbox/ ./sandbox/

ENV GUNICORN_WORKERS=4
ENV GUNICORN_THREADS=2
ENV APP_PORT=8080

EXPOSE 8080

CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${APP_PORT} --workers ${GUNICORN_WORKERS} --threads ${GUNICORN_THREADS} --timeout 120 sandbox.app:app"]
