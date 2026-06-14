FROM python:3.11-slim

WORKDIR /app

# Install Node for building frontend
RUN apt-get update && apt-get install -y curl && \
    curl -fsSL https://deb.nodesource.com/setup_20.x | bash - && \
    apt-get install -y nodejs && \
    rm -rf /var/lib/apt/lists/*

# Python deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Build React frontend
COPY web/ ./web/
RUN cd web && npm install && npm run build

# Copy bot and API
COPY bot/ ./bot/
COPY web_api/ ./web_api/
COPY start.sh .
RUN chmod +x start.sh

EXPOSE 8000

CMD ["./start.sh"]
