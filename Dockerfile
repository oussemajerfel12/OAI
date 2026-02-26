FROM python:3.11-slim

WORKDIR /app

RUN pip install fastapi uvicorn

COPY oai_server.py /app/

ENV XML_Folder=/app/oai_aire_records

EXPOSE 8082

CMD ["uvicorn", "oai_server:app", "--host", "0.0.0.0", "--port", "8082", "--reload"]
