import logging
import os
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


class Message:
    destination_host: str
    destination_port: int
    message: bytes

def send_message(message: Message, /, forwarding_host: str, forwarding_port: int, *, max_retries: int = 3, retry_delay: int = 3):
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.load_verify_locations('root_ca_forwarder.crt')

    # TODO poprawna reakcja na błąd połączenia - brak serwera pośredniczącego i brak serwera docelowego!
    # catch exception and log out that destination server or forwarding server is not available (in forwarding if cant connect to server then throw exception and send it to client and handle
    retries = 0
    while retries < max_retries:
        try:
            with socket.create_connection((forwarding_host, forwarding_port)) as sock:
                with context.wrap_socket(sock, server_hostname=forwarding_host) as secure_sock:
                    print(f"Connected to forwarder at {forwarding_host}:{forwarding_port}")
                    secure_sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 65536)  # Set to 64 KB

                    dest_ip = socket.inet_aton(message.destination_host)
                    header = struct.pack("!4sH", dest_ip, message.destination_port)

                    a = secure_sock.send(header + message.message)
                    print(f"Sent {a} bytes to forwarder")
                    print(f"{len(header + message.message)} bytes sent to forwarder")
                    data = b""
                    while True:
                        part = secure_sock.recv(MAX_MESSAGE_LENGTH)
                        data += part
                        # logger.info(f"Received {len(data)} bytes from client")
                        if part.decode()[:5] == "ERROR":
                            logger.error(f"Error from server: {data.decode()}", flush=True)
                            logger.error("-----------------Error HANDLING (Server not online)...------------------")
                            logger.error("Retrying to send message in 3 seconds...") # in fact 3 + some delay 
                            time.sleep(3)
                            # data = b"" # not necesarry i guess
                            send_message(message, forwarding_host, forwarding_port)
                            return
                        elif not part or len(part) < MAX_MESSAGE_LENGTH:
                            break

                    if not data:
                        return
                    logger.info(f"Received {len(data)} bytes from forwarder")
                    # TODO sprawdzenie poprawności otrzymanej wiadomości...
                    print(f"Response from server: {data.decode()}", flush=True)
        except OSError as e:
            if e.errno == Error.NO_ROUTE_TO_FORWARDER.value:
                logger.error(f"No route to host: Unable to reach forwarding service at {forwarding_host}:{forwarding_port}")
            retries += 1
            if retries < max_retries: # TODO try another forwarder !!!
                logger.error(f"Retrying to connect in {retry_delay} seconds... (Attempt {retries + 1}/{max_retries})")
                time.sleep(retry_delay)
            else:
                print("Max retries reached... closing^^")
                break


def main():
    time.sleep(3)
    FORWARDER_HOST = os.environ.get('FORWARDER_HOST', '')
    FORWARDER_PORT = int(os.environ.get('FORWARDER_PORT', 8000))
    DESTINATION_HOST = os.environ.get('DESTINATION_HOST', '')
    DESTINATION_PORT = int(os.environ.get('DESTINATION_PORT', 9000))

    print(f"Forwarder host: {FORWARDER_HOST}:{FORWARDER_PORT}")
    print(f"Destination host: {DESTINATION_HOST}:{DESTINATION_PORT}")

    a = [f"{i} - Lorem ipsum dolor sit amet " for i in range(2000)]
    a = ''.join(a).encode()
    print(f"-------------------------------- SENDING {len(a)}--------------------------------")
    print(a.decode())
    print(f"-------------------------------- SENDING {len(a)}--------------------------------")


    message = Message()
    message.destination_host = DESTINATION_HOST
    message.destination_port = DESTINATION_PORT
    message.message = a

    send_message(message, forwarding_host=FORWARDER_HOST, forwarding_port=FORWARDER_PORT, max_retries=3, retry_delay=3)


if __name__ == "__main__":
    main()
