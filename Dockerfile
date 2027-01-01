FROM python:3.12-slim
WORKDIR /app
COPY server.py services_core.py ./
COPY data ./data
CMD ["python3", "server.py"]
