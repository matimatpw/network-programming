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


with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
    s.bind((HOST, port))
    while True:
        data, address = s.recvfrom(BUFFER_SIZE)
        try:
            length = struct.unpack('!I', data[:4])[0]
            message = struct.unpack(f'!{length-len(str(length))}c', data[4:])
            print(f"Received length: {length}, message: {message} from {address}")

            response_code = length if (len(str(length)) + len(message) == length) else 0
        except Exception as e:
            print(f"Error: {e}")
            response_code = 0
        finally:
            print(f"Sending response: {response_code}")
            response = struct.pack('!I', response_code)
            s.sendto(response, address)
