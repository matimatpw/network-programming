import logging
import os
import random
import socket
import ssl
import struct
import time
from enum import Enum

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
ch = logging.StreamHandler()
ch.setLevel(logging.DEBUG)
ch.setFormatter(formatter)
logger.addHandler(ch)

MAX_MESSAGE_LENGTH = int(os.environ.get('MAX_MESSAGE_LENGTH', 1024))


class Error(Enum):
    NO_ROUTE_TO_FORWARDER = 113
    CONNECTION_REFUSED = 111


class Message:
    destination_host: str
    destination_port: int
    message: bytes


def generate_test_data(size: int) -> bytes:
    return (str(size) + "A" * (size - len(str(size)))).encode()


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


def get_forwarder_list(forwarder_host: str, forwarder_port: int) -> None | list[str]:
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.load_verify_locations('root_ca_forwarder.crt')
    try:
        with socket.create_connection((forwarder_host, forwarder_port)) as sock:
            with context.wrap_socket(sock, server_hostname=forwarder_host) as secure_sock:
                logger.info(f"Connected to forwarder at {forwarder_host}:{forwarder_port}")
                secure_sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 65536)  # Set to 64 KB

                fwd_list = secure_sock.recv(21000)

                if not fwd_list:
                    return None

                rwd_list = fwd_list.decode().split(",")

                return rwd_list
    except ConnectionRefusedError as ce:
        if ce.errno == Error.CONNECTION_REFUSED.value:
            logger.error(f"Connection refused: Unable to reach forwarding service at {forwarder_host}:{forwarder_port}")
            return None 
    except ssl.SSLCertVerificationError as se:
        logger.error(f"SSL Certificate Verification Error: {se}")
        return None

def send_message(message: Message, /, forwarding_host: str, forwarding_port: int, *, max_retries: int = 3,
                 retry_delay: int = 3):
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.load_verify_locations('root_ca_forwarder.crt')

    for attempt in range(max_retries):
        logger.info(f"Attempting to connect to forwarder (Attempt {attempt + 1}/{max_retries})")
        try:
            code = retry_sending_message(message, forwarding_host, forwarding_port, context, max_retries=max_retries,
                                         retry_delay=retry_delay)
            if code == 0:
                break
        except OSError as e:
            if e.errno == Error.NO_ROUTE_TO_FORWARDER.value:
                logger.error(
                    f"No route to host: Unable to reach forwarding service at {forwarding_host}:{forwarding_port}")
                logger.info(f"Retrying to send message in {retry_delay} seconds...")
                time.sleep(retry_delay)
                continue
            else:
                logger.error(f"OSError occurred: {e}")
                continue
    if code != 0:
        logger.error(f"Max retries on forwarder reached")


def retry_sending_message(message: Message, /, forwarding_host: str, forwarding_port: int, context: ssl.SSLContext, *,
                          max_retries: int, retry_delay: int = 3):
    for attempt in range(max_retries):
        try:
            with socket.create_connection((forwarding_host, forwarding_port)) as sock:
                with context.wrap_socket(sock, server_hostname=forwarding_host) as secure_sock:
                    logger.info(f"Connected to forwarder at {forwarding_host}:{forwarding_port}")
                    secure_sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 65536)

                    dest_ip = socket.inet_aton(message.destination_host)
                    header = struct.pack("!4sH", dest_ip, message.destination_port)

                    logger.info(f"Attempting to send to server (Attempt {attempt + 1}/{max_retries})")
                    a = secure_sock.send(header + message.message)

                    logger.info(f"Sent {a} bytes to forwarder")
                    logger.info(f"{len(header + message.message)} bytes sent to forwarder")
                    data = b""
                    err = False
                    while True:
                        part = secure_sock.recv(MAX_MESSAGE_LENGTH)
                        data += part
                        if part.decode()[:5] == "ERROR":
                            err = True
                            break
                        elif not part or len(part) < MAX_MESSAGE_LENGTH:
                            err = False
                            break
                    if not data:
                        return 0

                    if err:
                        logger.error(f"Error from server: {data.decode()}")
                        logger.error("-----------------Error HANDLING (Server not online)-----------------")
                        logger.info("Retrying to send message in 3 seconds...")  # in fact 3 + some delay
                        time.sleep(retry_delay)
                        continue
                    else:
                        logger.info(f"Received {len(data)} bytes from forwarder")
                        logger.info(f"Response from server: {data.decode()[:20]}")

                        if validate_test_data(data) and len(data) == len(message.message):
                            logger.info("Data validation successful - test passed")
                            return 0
                        else:
                            return 1
        except ssl.SSLCertVerificationError as se:
            logger.error(f"SSL Certificate Verification Error: {se}")
            return 0

    logger.error("Max retries on server reached")
    return 0


def main():
    time.sleep(3)
    FORWARDER_HOST = os.environ.get('FORWARDER_HOST', '')
    FORWARDER_PORT = int(os.environ.get('FORWARDER_PORT', 8000))
    DESTINATION_HOST = os.environ.get('DESTINATION_HOST', '')
    DESTINATION_PORT = int(os.environ.get('DESTINATION_PORT', 9000))
    TEST_DATA_SIZE = int(os.environ.get('TEST_DATA_SIZE', 2000))

    logger.info(f"Forwarder host: {FORWARDER_HOST}:{FORWARDER_PORT}")
    logger.info(f"Destination host: {DESTINATION_HOST}:{DESTINATION_PORT}")
    logger.info(f"Test data size: {TEST_DATA_SIZE}")

    message = Message()
    message.destination_host = DESTINATION_HOST
    message.destination_port = DESTINATION_PORT
    message.message = generate_test_data(TEST_DATA_SIZE)

    if not validate_test_data(message.message):
        logger.error("Generated test data is not valid")
        return

    fwd_list = get_forwarder_list(FORWARDER_HOST, FORWARDER_PORT + 1)
    if fwd_list is None:
        logger.error("Unable to get forwarder list")
        return
    logger.info(f"Forwarder list: {fwd_list}")

    forwarder = random.choice(fwd_list)
    fwd_host = forwarder.split(":")[0]
    fwd_port = int(forwarder.split(":")[1])

    send_message(message, forwarding_host=fwd_host, forwarding_port=fwd_port, max_retries=5, retry_delay=3)


if __name__ == "__main__":
    main()
