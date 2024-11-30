import logging
import socket
import struct
from io import BytesIO

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

HOST = "0.0.0.0"
PORT = 8000
BASE_NODE_SIZE = 6
TEXT_LENGTH_SIZE = 2
BUFFER_SIZE = 204800


class Node:
    def __init__(self, value16, value32, string):
        self.value16: int = value16
        self.value32: int = value32
        self.string: str = string
        self.next_node: Node | None = None

    def __str__(self):
        return f"Node -> int16: {self.value16}, int32: {self.value32}, Text: {self.string}"


def read_until(buffer, end_byte):
    result = bytearray()
    while True:
        byte = buffer.read(1)
        if not byte or byte == end_byte:
            break
        result.extend(byte)
    return result.decode('utf-8')


def unpack_node(buffer):
    value16 = struct.unpack('!H', buffer.read(2))[0]
    value32 = struct.unpack('!I', buffer.read(4))[0]
    string = read_until(buffer, b'\0')
    return Node(value16, value32, string)


def unpack_nodes(data: bytes):
    buffer = BytesIO(data)
    # nodes = []
    first = None
    previous = None

    while buffer.tell() < len(data):
        try:
            node = unpack_node(buffer)
            if not first:
                first = node
            if previous:
                previous.next_node = node
            previous = node
        except struct.error as e:
            logger.error(f"Error unpacking node: {e}")
            break

    return first


def main():
    logger.info(f"Starting server on {HOST}:{PORT}")

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.bind((HOST, PORT))
        server_socket.listen()
        logger.info("Waiting for connections...")

        while True:
            conn, addr = server_socket.accept()
            logger.info(f"Connection from {addr}")

            with conn:
                data = conn.recv(BUFFER_SIZE)
                if not data:
                    logger.info("Connection closed by client")
                    break
                node = unpack_nodes(data)
                while node:
                    logger.info(f"Node -> int16: {node.value16}, int32: {node.value32}, Text: {node.string}")
                    node = node.next_node


if __name__ == "__main__":
    main()
