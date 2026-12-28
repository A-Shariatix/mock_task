FROM python:3.12.16-slim

WORKDIR /code

RUN pip install fastapi uvicorn asyncpg redis

COPY code.py /code

ENTRYPOINT ["uvicorn", "code:app", "--reload", "--host", "0.0.0.0", "--port", "8000"]

