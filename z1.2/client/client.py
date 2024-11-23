import socket
import sys
import struct
import logging

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

SOCKET_TIMEOUT = 0.5
PACKET_SIZE = 512


if len(sys.argv) < 2:
    logger.info("Usage: python client.py <host> <port>")
    sys.exit(1)
else:
    HOST = sys.argv[1]
    port = int(sys.argv[2])

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
    s.settimeout(SOCKET_TIMEOUT)
    index = 1
    send_new_packet = True
    message = "a" * (PACKET_SIZE - 4)
    while True:
        try:
            packed_data = struct.pack(f"!I{PACKET_SIZE - 4}s", index, message.encode())
            logger.info(f"Sending message with index: {index}")
            s.sendto(packed_data, (HOST, port))

            data = s.recv(PACKET_SIZE)
            response = struct.unpack("!I", data[:4])[0]
            if response == index:
                logger.info(f"Server acknowledged message with index: {index}")
                index = (index + 1) % (2 ** 32)
                if index == 0:
                    index += 1
            elif response == 0:
                logger.info(f"Server received incorrect packet {index} Resending...")
            elif response < index:
                logger.info(f"Server acknowledged old packet {response} Current packet is {index} Skipping...")
                send_new_packet = False


        except socket.timeout as t:
            logger.info(f"Server didn't acknowledge message with index: {index} Resending...")
