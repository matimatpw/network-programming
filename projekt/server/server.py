import socket
import os
import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
ch = logging.StreamHandler()
ch.setLevel(logging.DEBUG)
ch.setFormatter(formatter)
logger.addHandler(ch)
MAX_MESSAGE_LENGTH = int(os.environ.get('MAX_MESSAGE_LENGTH', 1024))


def start_server(host='0.0.0.0', port=9000):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind((host, port))
        sock.listen(5)
        logger.info(f"Server listening on {host}:{port}\n MAX_MESSAGE_LENGTH: {MAX_MESSAGE_LENGTH}")

        while True:
            conn, addr = sock.accept()
            logger.info(f"Connection from {addr}")
            data = conn.recv(MAX_MESSAGE_LENGTH)
            logger.info(f'Received {len(data)} bytes')

            if not data:
                break
            response = f"Server received: {data.decode()}"
            conn.sendall(response.encode())
            logger.info("Response sent")


if __name__ == "__main__":
    start_server()
