import os
import socket
import struct
import ssl
import time

MAX_MESSAGE_LENGTH = int(os.environ.get('MAX_MESSAGE_LENGTH', 1024))


class Message:
    destination_host: str
    destination_port: int
    message: bytes

def send_message(message: Message, forwarding_host: str, forwarding_port: int):
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.load_verify_locations('root_ca_forwarder.crt')

    # TODO poprawna reakcja na błąd połączenia - brak serwera pośredniczącego i brak serwera docelowego!
    with socket.create_connection((forwarding_host, forwarding_port)) as sock:
        with context.wrap_socket(sock, server_hostname=forwarding_host) as secure_sock:
            print(f"Connected to forwarder at {forwarding_host}:{forwarding_port}")

            dest_ip = socket.inet_aton(message.destination_host)
            header = struct.pack("!4sH", dest_ip, message.destination_port)

            secure_sock.sendall(header + message.message)
            print(f"{len(header + message.message)} bytes sent to forwarder")
            response = secure_sock.recv(MAX_MESSAGE_LENGTH)
            # TODO sprawdzenie poprawności otrzymanej wiadomości...
            print(f"Response from server: {response.decode()}", flush=True)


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

    send_message(message, forwarding_host=FORWARDER_HOST, forwarding_port=FORWARDER_PORT)


if __name__ == "__main__":
    main()
