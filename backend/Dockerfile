FROM ghcr.io/astral-sh/uv:0.13.5 AS uv
FROM python:3.13-slim
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project
COPY . .
COPY --from=berita_assets \
    /berita-ppdb.png /berita-asas.png /berita-milad.png \
    /hero-wirogunan-hd-2.jpg /selayang-wirogunan-hd.png \
    /brosur-spmb-depan.jpg /brosur-spmb-belakang.jpg \
    /tahfidz2.png /program-quran-camp.png \
    ./seed-assets/
ENV PATH="/app/.venv/bin:$PATH" \
    PORT=8000 \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_NO_SYNC=1 \
    UV_CACHE_DIR=/tmp/uv-cache
RUN groupadd --gid 10001 django \
    && useradd --uid 10001 --gid django --no-create-home django \
    && install -d -o django -g django /app/staticfiles /srv/media
USER django
RUN SECRET_KEY="$(python -c 'from secrets import token_urlsafe; print(token_urlsafe(48))')" \
    DEBUG=False python manage.py collectstatic --noinput
EXPOSE 8000
CMD ["sh", "/app/start-docker.sh"]
