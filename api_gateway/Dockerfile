FROM python:3.9

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app
COPY proto/ ./proto

RUN python -m grpc_tools.protoc -I./proto --python_out=./app --grpc_python_out=./app ./proto/auth.proto

ENV PYTHONPATH=/app

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]