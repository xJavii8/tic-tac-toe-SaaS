# Base image
FROM python:3.13.7-slim AS base

WORKDIR /app

COPY requirements.txt .

RUN pip install -r requirements.txt

COPY src/ ./src/
COPY entrypoint.sh .

# Make script executable
RUN chmod +x entrypoint.sh

# Dev / prod runtime
FROM base AS runtime

CMD ["./entrypoint.sh"]

# Test runtime
FROM base AS test

RUN apt-get update && apt-get install -y postgresql-client && rm -rf /var/lib/apt/lists/*

COPY requirements-tests.txt .

RUN pip install -r requirements-tests.txt

COPY tests/ ./tests/
COPY runTests.sh .

RUN chmod +x runTests.sh

CMD ["./runTests.sh"]