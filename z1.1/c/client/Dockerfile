FROM gcc:latest

WORKDIR /app

COPY client.c .

RUN g++ -o client client.c

CMD ["./client", "127.0.0.1", "8000"]
