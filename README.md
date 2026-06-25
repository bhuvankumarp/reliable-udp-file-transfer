# Reliable UDP File Transfer (RDT)

This repository contains a simple **reliable file transfer** implementation over UDP using a stop-and-wait / sliding-window style protocol.

- `server.py` runs a UDP server that can send files in fixed-size chunks.
- `client.py` connects to the server and downloads files reliably, with support for resuming partial transfers.

## 🧩 How it works

- The **server** sends file chunks labeled with sequence numbers and waits for acknowledgements.
- The **client** writes received chunks to a file and sends back ACKs.
- A SHA-256 digest is computed for the file and verified at the end of the transfer.

## 🚀 Quick Start

### 1) Start the server

Run the server in a terminal.

```bash
python server.py
```

The server listens on `UDP 0.0.0.0:5000` and will serve any file that exists in the current directory.

### 2) Run the client

In another terminal, run the client and supply the filename you want to download.

```bash
python client.py
```

Then enter the filename when prompted (for example: `hello.txt` or `big.bin`).

The client saves the received file as `received_<original_filename>`.

## 🔁 Resume interrupted transfers

If a transfer is interrupted, rerun `client.py` and request the same filename. The client will detect the partially downloaded file and resume from the last received chunk.

## 🔒 Robustness Features

This implementation includes several enhancements to ensure reliable delivery and robustness:
- **Out-of-Order ACK Sliding Window**: The server advances the sliding window correctly even if ACKs are received out-of-order, preventing window stalling.
- **Deadlock Prevention on Lost ACKs**: The client resends ACKs for duplicate segments (`seq < expected`) to prevent the server from looping indefinitely if an ACK is lost.
- **Accurate File Truncation**: During resume operations, the client truncates any incomplete chunk data to align exactly with `resume_chunk * CHUNK_SIZE`, preventing duplicate/misaligned bytes.
- **Graceful Error Handling**: The server handles connection reset and socket errors gracefully if the client disconnects or terminates abruptly.

## 📁 Example files

- `hello.txt` – sample text file
- `big.bin`, `big1.bin`, `big2.bin`, `big3.bin` – sample binary files

## ⚙️ Configurable parameters

These values are defined at the top of each script.

- `PORT` — UDP port used by the server and client (default: `5000`)
- `CHUNK_SIZE` — transfer chunk size (default: `1024` bytes)
- `WINDOW_SIZE` (server only) — number of in-flight packets allowed before waiting for ACKs
- `DELAY` (server only) — artificial delay between packets to simulate network conditions

## 🧪 Notes

- This implementation is intended for learning and experimentation. It is **not** production-grade.
- It assumes a reliable local network; packet loss or reordering may still cause issues that are not fully handled.

---

If you want to extend this project, consider adding:
- better packet loss/reordering handling
- configurable timeout/backoff
- support for multiple simultaneous clients
- packet integrity checks beyond sequence numbering
