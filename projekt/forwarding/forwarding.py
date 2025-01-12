import socket
import ssl
import struct
import os
import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
ch = logging.StreamHandler()
ch.setLevel(logging.DEBUG)
ch.setFormatter(formatter)
logger.addHandler(ch)


def start_forwarder(host='127.0.0.1', port=8000):
    client_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    client_context.load_cert_chain(certfile='forwarder.crt', keyfile='forwarder.key')

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_sock:
        client_sock.bind((host, port))
        client_sock.listen(5)
        logger.info(f"Forwarder listening on {host}:{port}")

        with client_context.wrap_socket(client_sock, server_side=True) as client_secure_sock:
            while True:
                conn, addr = client_secure_sock.accept()
                logger.info(f"Client connected: {addr}")
                handle_client(conn)


def handle_client(connection: ssl.SSLSocket):
    data = connection.recv(int(os.environ['MAX_MESSAGE_LENGTH']))
    if not data:
        return

    dest_info = data[:6]
    data = data[6:]
    dest_ip, dest_port = struct.unpack("!4sH", dest_info)
    dest_ip = socket.inet_ntoa(dest_ip)
    logger.info(f"Forwarding data to {dest_ip}:{dest_port}")

    # Forward data to server
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_ssock:
        server_ssock.connect((dest_ip, dest_port))
        logger.info(f"Connected to server at {dest_ip}:{dest_port}")

        # TODO węzeł pośredniczący powinien wprowadzać pseudolosowe opóźnienia i dokonywać zmiany rozmiaru/segmentacji
        # TODO przesyłanego strumienia ruchu.
        server_ssock.sendall(data)

        response = server_ssock.recv(int(os.environ['MAX_MESSAGE_LENGTH']))

    # Send server response back to client
    connection.sendall(response)


if __name__ == "__main__":
    start_forwarder()
