FROM mcr.microsoft.com/playwright/python:v1.53.0-jammy

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN playwright install --with-deps chromium chrome

RUN apt-get update && apt-get install -y --no-install-recommends xvfb && rm -rf /var/lib/apt/lists/*

RUN printf '#!/bin/sh\nXvfb :99 -screen 0 1920x1080x24 &\nexport DISPLAY=:99\nexec "$@"\n' > /usr/local/bin/xdisplay && \
    chmod +x /usr/local/bin/xdisplay

COPY src ./src

RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

WORKDIR /app/src
ENTRYPOINT ["python", "-m", "main"]