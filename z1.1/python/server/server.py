import socket
import sys
import struct

HOST = '127.0.0.1'
BUFFER_SIZE = 1024 * 1024

if (len(sys.argv) < 2):
    print("no port provided, using default port 8000")
    port = 8000
else:
    port = int(sys.argv[1])

print(f"Listening on {HOST}:{port}")


def is_received_data_correct(data: bytes) -> bool:
    data_str = data.decode()
    return len(data_str) == int(data_str.rstrip('a'))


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

        if not is_received_data_correct(data):
            print("Error in data")
        else:
            s.sendto("1", address)
