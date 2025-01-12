import socket
import ssl
import os

def start_server(host='127.0.0.1', port=9000):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind((host, port))
        sock.listen(5)
        print(f"Server listening on {host}:{port}")

        while True:
            conn, addr = sock.accept()
            print(f"Connection from {addr}")
            data = conn.recv(int(os.environ['MAX_MESSAGE_LENGTH']))

            if not data:
                break
            response = f"Server received: {data.decode()}"
            conn.sendall(response.encode())


if __name__ == "__main__":
    start_server()
