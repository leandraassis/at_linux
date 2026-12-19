FROM python:3.12-slim

WORKDIR /app

COPY monte_carlo_docker.py .

RUN mkdir -p /app/logs
ENV LOG_FILE=/app/logs/monte_carlo.log
ENV PYTHONUNBUFFERED=1

ENTRYPOINT ["python3", "monte_carlo_docker.py", "--somente-paralelo"]
CMD ["--n-tasks", "40", "--chunk-size", "500000"]
