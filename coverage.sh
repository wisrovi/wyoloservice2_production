#!/bin/bash
# Calculates test coverage inside a Docker container
echo "Calculating test coverage in Docker container..."
docker run --rm -e PYTHONDONTWRITEBYTECODE=1 -v $(pwd):/app -w /app python:3.10-slim bash -c "pip install --no-cache-dir pytest pytest-cov pyyaml && pytest --cov=. --cov-report=term-missing tests/"
