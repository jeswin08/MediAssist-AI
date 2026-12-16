FROM python:3.13-slim AS packages
COPY --from=ghcr.io/astral-sh/uv:0.13.16 /uv /usr/local/bin/uv
COPY requirements.txt /tmp/requirements.txt
RUN --mount=type=cache,target=/root/.cache/uv --mount=type=bind,source=vendor,target=/cache <<'SH'
set -eu
uv venv /venv
if [ -d /cache/wheels ]; then
    set -- --no-index --find-links /cache/wheels
fi
UV_HTTP_TIMEOUT=120 uv pip install --python /venv/bin/python -r /tmp/requirements.txt "$@"
SH

FROM python:3.13-slim
RUN --mount=type=bind,source=vendor,target=/cache <<'SH'
set -eu
if [ -d /cache/debian ]; then
    echo "deb file:/cache/debian trixie main" > /etc/apt/sources.list
    echo 'Dir::Etc::sourceparts "-"; Acquire::Languages "none";' >/etc/apt/apt.conf.d/99cache
fi
apt-get update
apt-get install -y --no-install-recommends tesseract-ocr poppler-utils
rm -rf /var/lib/apt/lists/* /etc/apt/apt.conf.d/99cache
if [ -d /cache/debian ]; then rm /etc/apt/sources.list; fi
useradd --create-home worker
SH
COPY --from=packages /venv /venv
ENV PATH="/venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv/backend
COPY app app
COPY migrations migrations
COPY alembic.ini entrypoint.sh ./
RUN mkdir -p storage && chown worker storage
USER worker
HEALTHCHECK --interval=10s --timeout=3s --start-period=30s CMD python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8000/health',timeout=2)"
ENTRYPOINT ["sh","entrypoint.sh"]
