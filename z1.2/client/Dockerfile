FROM python:3
RUN apt update
RUN apt install -y iproute2

WORKDIR /app
COPY client.py .
COPY start_client.sh .

ENTRYPOINT ["./start_client.sh"]
