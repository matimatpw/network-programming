FROM gcc:latest

WORKDIR /app

COPY client.c .

RUN g++ -o client client.c

ENTRYPOINT ["./client"]
