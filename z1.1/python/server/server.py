import socket
import sys


HOST = '127.0.0.1'
port = 8000

BUFFER_SIZE = 1024 * 1024

s =  socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.bind((HOST, port))

while True:
    message = s.recv(BUFFER_SIZE)
    try:
        decoded_message = message.decode("utf-8")
    except UnicodeDecodeError:
        # print(type(message))
        pass

    print(decoded_message)

