FROM python:3.12.16-slim

WORKDIR /code

RUN pip install fastapi uvicorn asyncpg redis

RUN apt update && apt install -y curl

COPY code.py /code

ENTRYPOINT ["uvicorn", "code:app", "--reload", "--host", "0.0.0.0", "--port", "8000"]

