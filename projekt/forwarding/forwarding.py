import logging
import os
import random
import socket
import ssl
import struct
import threading
import time

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
ch = logging.StreamHandler()
ch.setLevel(logging.DEBUG)
ch.setFormatter(formatter)
logger.addHandler(ch)

MAX_MESSAGE_LENGTH = int(os.environ.get('MAX_MESSAGE_LENGTH', 1024))
logger.info(f"MAX_MESSAGE_LENGTH: {MAX_MESSAGE_LENGTH}")


def list_broadcast(host='0.0.0.0', port=8001):
    client_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    client_context.load_cert_chain(certfile='forwarder.crt', keyfile='forwarder.key')

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_sock:
        client_sock.bind((host, port))
        client_sock.listen(5)
        logger.info(f"Forwarder List Broadcaster listening on {host}:{port}")
        with client_context.wrap_socket(client_sock, server_side=True) as client_secure_sock:
            while True:
                try:
                    conn, addr = client_secure_sock.accept()
                    logger.info(f"Client connected to List Broadcaster: {addr}")
                    conn.sendall(os.environ.get('FORWARDER_LIST').encode()) 
                    conn.close()
                except ssl.SSLError as se:
                    logger.error(f"SSL Error: {se}")

def start_forwarder(host='0.0.0.0', port=8000):
    client_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    client_context.load_cert_chain(certfile='forwarder.crt', keyfile='forwarder.key')

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_sock:
        client_sock.bind((host, port))
        client_sock.listen(5)
        logger.info(f"Forwarder listening on {host}:{port}")
        client_sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 65536)

        with client_context.wrap_socket(client_sock, server_side=True) as client_secure_sock:
            while True:
                try:    
                    conn, addr = client_secure_sock.accept()
                    logger.info(f"Client connected: {addr}")
                    client_thread = threading.Thread(target=handle_client, args=(conn,))
                    client_thread.daemon = True  # Optional: ensures threads close when main program exits
                    client_thread.start()
                except ssl.SSLError as se:
                    logger.error(f"SSL Error: {se}")

def handle_client(connection: ssl.SSLSocket):
    try:
        data = b""
        while True:
            part = connection.recv(MAX_MESSAGE_LENGTH)
            data += part
            if not part or len(part) < MAX_MESSAGE_LENGTH:
                break

        if not data:
            return
        logger.info(f"Received {len(data)} bytes from client")

        dest_info = data[:6]
        data = data[6:]
        dest_ip, dest_port = struct.unpack("!4sH", dest_info)
        dest_ip = socket.inet_ntoa(dest_ip)

        logger.info("Data received from client, forwarding now...")
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_ssock:
            try:
                server_ssock.connect((dest_ip, dest_port))
                delay = random.uniform(0.01, 0.2)
                logger.info(f"Connected to server at {dest_ip}:{dest_port}. Delay: {delay}")
                time.sleep(delay)
                server_ssock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)

                data_len = len(data)
                data_sent = 0
                while data_sent < data_len:
                    send_bytes = random.randint(1000, 1500) if data_len - data_sent > MAX_MESSAGE_LENGTH else data_len - data_sent
                    server_ssock.sendall(data[data_sent:data_sent+send_bytes])
                    logger.info(f"Sent {send_bytes} bytes [{data_sent + send_bytes}/{data_len}]")
                    data_sent += send_bytes

                server_ssock.settimeout(5)
                data = b""
                while True:
                    try:
                        part = server_ssock.recv(MAX_MESSAGE_LENGTH)
                        data += part
                        if not part:
                            break
                    except socket.timeout:
                        logger.info(f"Connection timed out, received {len(data)} bytes")
                        break

                if not data:
                    data += b"ERROR: No data received from server"
                logger.info(f"Received {len(data)} bytes from server")
            except OSError as e:
                if e.errno == 113:
                    logger.error(f"No route to host: Unable to reach destination service at {dest_ip}:{dest_port}")
                    error_message = f"ERROR: No route to host. Unable to reach destination service at {dest_ip}:{dest_port}"
                else:
                    logger.error(f"OSError occurred: {e}")
                    error_message = f"ERROR: An unexpected error occurred: {str(e)}"
                connection.sendall(error_message.encode())
                return
                
        connection.sendall(data)
        logger.info(f"Sent {len(data)} bytes back to client")

    finally:
        connection.close()


if __name__ == "__main__":
    client_thread = threading.Thread(target=list_broadcast)
    client_thread.daemon = True 
    client_thread.start()
    start_forwarder()
