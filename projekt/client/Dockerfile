FROM python:3
WORKDIR /app
COPY client.py .
COPY root_ca_forwarder.crt .

ENTRYPOINT ["python", "client.py"]