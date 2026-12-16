"""Deterministic IPv4 datagrams. No network I/O."""
from ipaddress import IPv4Address
from struct import pack, iter_unpack


def checksum(data):
    words = iter_unpack('!H', data + bytes(len(data) % 2))
    value = sum(n for n, in words)
    while value >> 16:
        value = (value & 65535) + (value >> 16)
    return value ^ 65535


def samples():
    query = pack('!6H', 41, 256, 1, 0, 0, 0) + b'\x03lab\x07example\x00\x00\x01\x00\x01'
    rows = [
        (17, 51000, 53, query),
        (6, 51001, 9000, b'hello'),
        (6, 9000, 51001, b'ready'),
        (17, 51002, 9100, b'temp=21'),
        (1, 0, 0, b'ping'),
        (6, 51003, 80, b'GET /status HTTP/1.1\r\nHost: lab.example\r\n\r\n'),
        (6, 80, 51003, b'HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\nOK'),
        (17, 9100, 51002, b'ack'),
        (1, 0, 0, b'ping'),
        (6, 51001, 9000, b'done'),
    ]
    for i, (proto, src, dst, body) in enumerate(rows):
        reverse = i in (2, 6, 7, 8)
        endpoints = [IPv4Address(x).packed for x in ('192.0.2.10', '198.51.100.20')]
        addresses = b''.join(endpoints[::-1] if reverse else endpoints)
        if proto == 1:
            segment = pack('!BBHHH', 0 if reverse else 8, 0, 0, 9, 1) + body
            segment = segment[:2] + pack('!H', checksum(segment)) + segment[4:]
        elif proto == 17:
            segment = pack('!4H', src, dst, len(body) + 8, 0) + body
        else:
            segment = pack('!HHIIBBHHH', src, dst, 1, 1, 80, 24, 4096, 0, 0) + body
            pseudo = addresses + pack('!BBH', 0, 6, len(segment))
            segment = segment[:16] + pack('!H', checksum(pseudo + segment)) + segment[18:]
        header = pack('!BBHHHBBH', 69, 0, 20 + len(segment), i, 0, 64, proto, 0) + addresses
        packet = header[:10] + pack('!H', checksum(header)) + addresses + segment
        yield {'utc': f'2026-01-01T12:00:{i:02}Z', 'hex': packet.hex()}
