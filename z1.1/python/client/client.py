import socket
import sys
import struct

HOST = '127.0.0.1'
BUFFER_SIZE = 1024 * 1024

if len(sys.argv) < 2:
    print("no port provided, using default port 8000")
    port = 8000
else:
    port = int(sys.argv[1])

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
    size = 5
    max_size = 0
    while True:
        try:
            message = ("a" * (size - 4))
            packed_data = struct.pack(f'!I{size - 4}s', size, message.encode())

            print(f"Trying to send message with size {size}")
            s.sendto(packed_data, (HOST, port))
            data = s.recv(BUFFER_SIZE)
            response = struct.unpack('!I', data[:4])[0]
            max_size = size
            size *= 2
            print(f"Received response from server: {response}")
            if response == 0:
                size = max_size + (size - max_size) // 2
                if size == max_size:
                    break

        except OSError as e:
            size = max_size + (size - max_size) // 2
            if size == max_size:
                break

print(f"Maximum message size: {max_size}")
