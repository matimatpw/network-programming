import socket
import struct
import ssl


class Message:
    destination_host: str
    destination_port: int
    message: bytes


def send_message(message: Message, forwarding_host: str, forwarding_port: int):
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.load_verify_locations('root_ca_forwarder.crt')

    with socket.create_connection((forwarding_host, forwarding_port)) as sock:
        with context.wrap_socket(sock, server_hostname=forwarding_host) as secure_sock:
            print(f"Connected to forwarder at {forwarding_host}:{forwarding_port}")

            dest_ip = socket.inet_aton(message.destination_host)
            header = struct.pack("!4sH", dest_ip, message.destination_port)

            secure_sock.sendall(header + message.message)
            response = secure_sock.recv(1024)
            print(f"Response from server: {response.decode()}")


def main():
    destination_host = '127.0.0.1'
    destination_port = 9000

    message = Message()
    message.destination_host = destination_host
    message.destination_port = destination_port
    message.message = b"Hello, Server!"

    send_message(message, forwarding_host='127.0.0.1', forwarding_port=8000)


if __name__ == "__main__":
    main()
