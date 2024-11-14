import socket
import sys


# size = 1024 * 64 - 29 # max size
# size = 1024 * 64 - 28
# print(size)
# exit()

ip = '127.0.0.1'
port = 8000

udp_socket =  socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
udp_socket.bind((ip, port))

def send_message(size):
    msg = (str(size) + (size - len(str(size))) * 'a').encode()
    udp_socket.send(msg)

size = 1
max_size = 0
while True:
    try:
        msg = (str(size) + (size - len(str(size))) * 'a').encode()
        udp_socket.sendto(msg, (ip, port))
        max_size = size
        size *= 2
    except OSError as e:
        size = max_size + (size - max_size) // 2
        if size == max_size:
            break

print(f"Maximum message size: {max_size}")