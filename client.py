import socket
import hashlib
import os
import time

SERVER_IP = "127.0.0.1"
PORT = 5000
CHUNK_SIZE = 1024


def sha256_file(filename):

    h = hashlib.sha256()

    with open(filename, 'rb') as f:

        while True:

            data = f.read(4096)

            if not data:
                break

            h.update(data)

    return h.hexdigest()


def progress_bar(progress, total):

    percent = int((progress / total) * 100)

    bar = "#" * (percent // 2) + "-" * (50 - percent // 2)

    print(f"\r[{bar}] {percent}%", end="")


client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

filename = input("Enter filename: ")

output = "received_" + filename

resume_chunk = 0

if os.path.exists(output):

    size = os.path.getsize(output)

    resume_chunk = size // CHUNK_SIZE

    print("Resuming from chunk", resume_chunk)

    with open(output, "r+b") as f:
        f.truncate(resume_chunk * CHUNK_SIZE)


request = f"{filename}|{resume_chunk}"

client.sendto(request.encode(), (SERVER_IP, PORT))


meta, addr = client.recvfrom(1024)

meta = meta.decode().split("|")

filesize = int(meta[1])
total_chunks = int(meta[2])
server_hash = meta[3]

file = open(output, "ab")

expected = resume_chunk

start = time.time()

while True:

    packet, _ = client.recvfrom(CHUNK_SIZE + 4)

    if packet == b"END":
        break

    seq = int.from_bytes(packet[:4], 'big')

    data = packet[4:]

    if seq == expected:

        print(f"\nRECEIVED SEGMENT {seq}")

        file.write(data)

        client.sendto(seq.to_bytes(4, 'big'), addr)

        expected += 1

        progress_bar(expected, total_chunks)

    elif seq < expected:

        # Resend ACK for duplicate segment to prevent server deadlock
        client.sendto(seq.to_bytes(4, 'big'), addr)


file.close()

end = time.time()

print("\nTRANSFER FINISHED")

local_hash = sha256_file(output)

if local_hash == server_hash:
    print("Integrity check PASSED")
else:
    print("Integrity check FAILED")

print("Time:", end - start, "seconds")

print("Throughput:", filesize / (end - start) / 1024, "KB/s")