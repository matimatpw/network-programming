import logging
import os
import socket

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
ch = logging.StreamHandler()
ch.setLevel(logging.DEBUG)
ch.setFormatter(formatter)
logger.addHandler(ch)
MAX_MESSAGE_LENGTH = int(os.environ.get('MAX_MESSAGE_LENGTH', 1024))


def validate_test_data(data: bytes) -> bool:
    decoded_data = data.decode()
    size = None
    characters = None

    for index, character in enumerate(decoded_data):
        if character.isdigit():
            continue
        size = int(decoded_data[:index])
        characters = decoded_data[index:]
        break

    if size is None or characters is None:
        return False
    if len(characters) != size - len(str(size)):
        return False
    if characters != "A" * (size - len(str(size))):
        return False

    return True


def start_server(host='0.0.0.0', port=9000):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind((host, port))
        sock.listen(5)
        logger.info(f"Server listening on {host}:{port}\n MAX_MESSAGE_LENGTH: {MAX_MESSAGE_LENGTH}")

        while True:
            conn, addr = sock.accept()
            logger.info(f"Connection from {addr}")
            conn.settimeout(3)
            data = b""
            while True:
                try:
                    part = conn.recv(MAX_MESSAGE_LENGTH)
                    data += part
                    if not part:
                        logger.info("Connection closed by client")
                    logger.info(f"Received {len(data)} bytes from client")
                    # if not part or len(part) < MAX_MESSAGE_LENGTH:
                    #     if not part:
                    #         logger.info("Connection closed by client")
                    #     break

                # do somehow so that serwer knows where to stop receiving data 
                except TimeoutError as e:
                    logger.error(f"Timeout: {e}")
                    break

            if not data:
                return

            logger.info(f"Received {len(data)} bytes from client abc")
            if not validate_test_data(data):
                logger.error("Data validation failed")
            else:
                logger.info("Data validation passed")

            # logger.info(f"Data received: {data.decode()}")
            # response = f"Server received: {data.decode()}"
            conn.sendall(data)
            # conn.sendall(response.encode())
            logger.info("Response sent")


if __name__ == "__main__":
    start_server()
