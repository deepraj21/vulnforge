FROM python:3.12-slim

# iputils-ping is required for the command-injection challenge.
# tini gives us a proper PID 1 so Ctrl-C / docker stop work cleanly.
RUN apt-get update \
 && apt-get install -y --no-install-recommends iputils-ping tini \
 && rm -rf /var/lib/apt/lists/*

RUN useradd --create-home --shell /bin/bash forge
WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p instance && chown -R forge:forge /app
USER forge

ENV HOST=0.0.0.0 \
    PORT=5000 \
    FLASK_DEBUG=0 \
    PYTHONUNBUFFERED=1

EXPOSE 5000

ENTRYPOINT ["/usr/bin/tini", "--"]
CMD ["python", "app.py"]
