FROM gcc:latest

WORKDIR /app

COPY server.c .

RUN g++ -o server server.c

ENTRYPOINT ["./server"]
