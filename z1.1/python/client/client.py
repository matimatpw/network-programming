import socket
import sys
import struct
import logging
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

BUFFER_SIZE = 1024 * 1024

if len(sys.argv) < 2:
    logger.info("Usage: python client.py <host> <port>")
    sys.exit(1)
else:
    HOST = sys.argv[1]
    port = int(sys.argv[2])

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
    size = 5
    max_size = 0
    while True:
        try:
            message = ("a" * (size - 4))
            packed_data = struct.pack(f'!I{size - 4}s', size, message.encode())

            logger.info(f"Trying to send message with size {size}")
            s.sendto(packed_data, (HOST, port))
            data = s.recv(BUFFER_SIZE)
            response = struct.unpack('!I', data[:4])[0]
            max_size = size
            size *= 2
            logger.info(f"Received response from server: {response}")
            if response == 0:
                size = max_size + (size - max_size) // 2
                if size == max_size:
                    break

        except OSError as e:
            size = max_size + (size - max_size) // 2
            if size == max_size:
                break

logger.info(f"Maximum message size: {max_size}")
