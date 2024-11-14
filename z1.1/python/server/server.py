import socket
import sys


HOST = '127.0.0.1'
BUFFER_SIZE = 1024 * 1024

if (len(sys.argv) < 2):
    print("no port provided, using default port 8000")
    port = 8000
else:
    port = int(sys.argv[1])

print(f"Listening on {HOST}:{port}")


with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
    s.bind((HOST, port))
    while True:
        data_address = s.recvfrom(BUFFER_SIZE)
        data, address = data_address
        print(f"Message from client: {data}")
        print(f"Client address: {address}")

        if not data:
            print("Error in datagram")
            break
        
        s.sendto(data, address)

