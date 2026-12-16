FROM python:3.12-bookworm AS sdk
WORKDIR /workspace
COPY docker/sdk/ /opt/setup/
ARG SDK_VERSIONS="1.0.0 1.2.1"
RUN python /opt/setup/install.py "$SDK_VERSIONS" \
    && chmod -R a+rX /opt/cangjie

FROM sdk AS libraries
COPY docker/stdx/ /opt/setup/stdx/
ARG WITH_STDX=1
RUN case "$WITH_STDX" in 0) ;; 1) python /opt/setup/stdx/install.py ;; *) exit 2 ;; esac

FROM libraries AS toolchain
ENV CANGJIE_SDK_ROOT=/opt/cangjie
COPY sandbox/compile.sh sandbox/runner.py sandbox/verify.py /opt/bench/sandbox/
WORKDIR /workspace

FROM toolchain AS sandbox
WORKDIR /opt/bench
COPY sandbox/requirements.txt ./
RUN python -m pip install --no-cache-dir --root-user-action=ignore --disable-pip-version-check -r requirements.txt
COPY datasets/*_Cangjie.jsonl ./datasets/
COPY sandbox/__init__.py sandbox/datasets.py sandbox/app.py ./sandbox/
ENV GUNICORN_WORKERS=4 GUNICORN_THREADS=2 APP_PORT=8080
RUN useradd --create-home sandbox
USER sandbox
EXPOSE 8080
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${APP_PORT} --workers ${GUNICORN_WORKERS} --threads ${GUNICORN_THREADS} --timeout 120 sandbox.app:app"]
