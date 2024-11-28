import socket
import sys
import struct
import logging

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# HOST = "0.0.0.0"
HOST = "127.0.0.1"
PACKET_SIZE = 512
TIMEOUT = 5.0


def validate_message(message: str, length: int) -> bool:
    length_matches = len(message) == length
    message_is_correct = all([c == "a" for c in message])
    return length_matches and message_is_correct


def main():
    if len(sys.argv) < 2:
        logger.info("no port provided, using default port 8000")
        port = 8000
    else:
        port = int(sys.argv[1])

    logger.info(f"Listening on {HOST}:{port}")

    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    s.bind((HOST, port))
    s.settimeout(TIMEOUT)
    s.listen(5)
    while True:
        try:
            conn, addr = s.accept()
        except socket.timeout:
            print("accept() timeout, restarting...")
            continue
        except KeyboardInterrupt:
            print("accept() interrupted, ending.")
            sys.exit(1)
        with conn:
            print('Connect from: ', addr)
            while True:
                data = conn.recv(PACKET_SIZE)
                if not data:
                    break
                int16, int32 = struct.unpack("!HI", data[:6])
                logger.info(f'Received: {int16}, {int32}')
        conn.close()
        print("Connection closed by client")
    s.close()

# try:
        #     message_index = struct.unpack("!I", data[:4])[0]
        #
        #     if len(data) != PACKET_SIZE:
        #         logger.info(
        #             "Received datagram length does not match the expected size of {}".format(PACKET_SIZE)
        #         )
        #         response_code = 0
        #         break
        #     message = struct.unpack(f"!{PACKET_SIZE-4}c", data[4:])
        #     message = "".join([c.decode() for c in message])
        #
        #     logger.info(
        #         f"Received datagram with index {message_index} from {address}"
        #     )
        #     response_code = (
        #         message_index if validate_message(message, PACKET_SIZE - 4) else 0
        #     )
        # except Exception as e:
        #     logger.info(f"Error: {e}")
        #     response_code = 0
        # finally:
        #     logger.info(f"Sending response: {response_code}")
        #     response = struct.pack("!I", response_code)
        #     s.sendto(response, address)

if __name__ == "__main__":
    main()
