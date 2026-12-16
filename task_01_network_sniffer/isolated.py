"""One self-generated IPv4 datagram in a new Linux network namespace."""
import os
import socket
import subprocess
import sys
from datetime import datetime, timezone
from src.loop import HOST, MESSAGE
from src.parse import parse


def validate(raw, sender, receiver):
    record = parse(dict(utc=datetime.now(timezone.utc).isoformat(), hex=raw.hex()))
    expected = dict(source=HOST, destination=HOST, sport=sender, dport=receiver,
                    protocol="UDP", length=28 + len(MESSAGE), preview=MESSAGE.decode())
    if any(record[k] != v for k, v in expected.items()):
        raise ValueError("Unexpected lab packet")
    return record


def main():
    if not sys.platform.startswith("linux") or not hasattr(os, "unshare"):
        sys.exit("Requires a disposable Linux lab with Python 3.12+ and namespace privileges.")
    os.unshare(os.CLONE_NEWNET)
    if [name for _, name in socket.if_nameindex()] != ["lo"]:
        sys.exit("Expected only loopback")
    subprocess.run(["/usr/sbin/ip", "link", "set", "lo", "up"], check=True)
    with socket.socket(type=socket.SOCK_DGRAM) as tx, socket.socket(type=socket.SOCK_DGRAM) as rx:
        for endpoint in (tx, rx):
            endpoint.settimeout(2)
            endpoint.bind((HOST, 0))
        tx.connect(rx.getsockname())
        rx.connect(tx.getsockname())
        with socket.socket(socket.AF_PACKET, socket.SOCK_DGRAM, 0) as tap:
            tap.settimeout(2)
            tap.bind(("lo", 0x0800))
            tx.send(MESSAGE)
            raw = tap.recv(1501)
        record = validate(raw, tx.getsockname()[1], rx.getsockname()[1])
        if rx.recv(256) != MESSAGE:
            raise ValueError("Delivery mismatch")
    print("PASS fresh network namespace | lo only | IPv4 capture and UDP delivery agree")
    for key, value in record.items():
        print(key, value)


if __name__ == "__main__":
    main()
