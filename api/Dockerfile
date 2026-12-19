FROM node:22-bookworm-slim AS ui
WORKDIR /ui
COPY web/package*.json ./
RUN npm ci
COPY web/ ./
RUN npm run build

FROM python:3.12-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends adb curl ca-certificates && rm -rf /var/lib/apt/lists/*
ARG TARGETARCH
RUN case "$TARGETARCH" in arm64) A=aarch64;; *) A=x86_64;; esac; \
    curl -fsSL -o /usr/local/bin/apkeep "https://github.com/EFForg/apkeep/releases/latest/download/apkeep-$A-unknown-linux-gnu" \
    && chmod +x /usr/local/bin/apkeep
WORKDIR /app
COPY api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY api/*.py ./
COPY --from=ui /ui/dist ./static
COPY site ./site
EXPOSE 8000
CMD ["gunicorn", "-b", "0.0.0.0:8000", "-w", "2", "--threads", "8", "--timeout", "1000", "app:app"]
