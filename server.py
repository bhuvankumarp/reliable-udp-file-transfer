import socket
import os
import hashlib
import threading
import time

SERVER_IP = "0.0.0.0"
PORT = 5000
CHUNK_SIZE = 1024
WINDOW_SIZE = 5
DELAY = 0.001


def sha256_file(filename):
    h = hashlib.sha256()

    with open(filename, 'rb') as f:
        while True:
            data = f.read(4096)
            if not data:
                break
            h.update(data)

    return h.hexdigest()


def send_file(filename, addr, start_chunk):

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    filesize = os.path.getsize(filename)
    total_chunks = (filesize // CHUNK_SIZE) + 1
    filehash = sha256_file(filename)

    meta = f"META|{filesize}|{total_chunks}|{filehash}"
    sock.sendto(meta.encode(), addr)

    base = start_chunk
    next_seq = start_chunk

    window = {}

    with open(filename, "rb") as f:

        f.seek(start_chunk * CHUNK_SIZE)

        while base < total_chunks:

            while next_seq < base + WINDOW_SIZE and next_seq < total_chunks:

                chunk = f.read(CHUNK_SIZE)

                packet = next_seq.to_bytes(4, 'big') + chunk

                print(f"SENDING SEGMENT {next_seq}")

                sock.sendto(packet, addr)

                window[next_seq] = packet

                next_seq += 1

                time.sleep(DELAY)

            try:

                sock.settimeout(2)

                ack, _ = sock.recvfrom(1024)

                ack_seq = int.from_bytes(ack, 'big')

                print(f"ACK RECEIVED {ack_seq}")

                if ack_seq in window:
                    del window[ack_seq]

                if ack_seq == base:
                    base += 1
                    while base < next_seq and base not in window:
                        base += 1

            except socket.timeout:

                print("TIMEOUT -> RETRANSMITTING WINDOW")

                if len(window) == 0:
                    break

                for p in window.values():
                    sock.sendto(p, addr)

            except socket.error as e:
                print(f"Socket error (client disconnected): {e}")
                break

    sock.sendto(b"END", addr)

    sock.close()

    print("TRANSFER COMPLETE ->", addr)


def handle_client(data, addr):

    if not data:
        return

    request = data.decode().split("|")

    filename = request[0]

    if len(request) > 1:
        start_chunk = int(request[1])
    else:
        start_chunk = 0

    if not os.path.exists(filename):
        print("FILE NOT FOUND")
        return

    thread = threading.Thread(
        target=send_file,
        args=(filename, addr, start_chunk)
    )

    thread.start()


def start_server():

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    sock.bind((SERVER_IP, PORT))

    print("Reliable UDP File Server Running")

    while True:

        data, addr = sock.recvfrom(1024)

        handle_client(data, addr)


if __name__ == "__main__":
    start_server()