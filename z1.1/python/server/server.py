import socket
import sys
import struct

HOST = '127.0.0.1'
BUFFER_SIZE = 1024 * 1024


def validate_message(message: str, length: int) -> bool:
    length_matches = len(message) == length
    message_is_correct = all([c == "a" for c in message])
    return length_matches and message_is_correct


def main():
    if len(sys.argv) < 2:
        print("no port provided, using default port 8000")
        port = 8000
    else:
        port = int(sys.argv[1])

    print(f"Listening on {HOST}:{port}")

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind((HOST, port))
        while True:
            data, address = s.recvfrom(BUFFER_SIZE)
            try:
                datagram_length = struct.unpack('!I', data[:4])[0]
                message_length = datagram_length - 4

                if datagram_length != len(data):
                    print("Received datagram length does not match the actual length")
                    response_code = 0
                    break
                message = struct.unpack(f'!{message_length}c', data[4:])
                message = "".join([c.decode() for c in message])

                print(
                    f"Received datagram size: {datagram_length}, Message length: {message_length}, message: {''.join(message)} from {address}")
                response_code = datagram_length if validate_message(message, message_length) else 0
            except Exception as e:
                print(f"Error: {e}")
                response_code = 0
            finally:
                print(f"Sending response: {response_code}")
                response = struct.pack('!I', response_code)
                s.sendto(response, address)


if __name__ == "__main__":
    main()
