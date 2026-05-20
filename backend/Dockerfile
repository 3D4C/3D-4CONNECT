FROM python:3.12-slim

WORKDIR /app
COPY requirements_docker.txt .

RUN pip install --no-cache-dir -r requirements_docker.txt

COPY . .

EXPOSE 8080

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"]
