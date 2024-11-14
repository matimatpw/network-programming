import socket
import sys


HOST = '127.0.0.1'

if (len(sys.argv) < 2):
    print("no port provided, using default port 8000")
    port = 8000
else:
    port = int(sys.argv[1])

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
    size = 1
    max_size = 0
    while True:
        try:
            msg = (str(size) + (size - len(str(size))) * 'a').encode()
            print(f"Trying to send message with size {size}")
            s.sendto(msg, (HOST, port))
            data = s.recv(size)
            max_size = size
            size *= 2
            print(f"Received {repr(data)}")
        except OSError as e:
            size = max_size + (size - max_size) // 2
            if size == max_size:
                break

print(f"Maximum message size: {max_size}")
