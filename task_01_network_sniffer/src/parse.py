"""Decode only the bounded teaching format."""
from datetime import datetime, timezone
from ipaddress import IPv4Address
from struct import unpack_from


def parse(sample, preview=80):
    if not isinstance(sample, dict) or not all(isinstance(sample.get(k), str) for k in ('utc', 'hex')):
        raise ValueError('Expected utc and hex strings')
    stamp = datetime.fromisoformat(sample['utc'])
    if not stamp.tzinfo or len(sample['hex']) > 3000:
        raise ValueError('Expected timezone and at most 1500 bytes')
    raw = bytes.fromhex(sample['hex'])
    if len(raw) < 20 or raw[0] != 69 or int.from_bytes(raw[2:4], 'big') != len(raw):
        raise ValueError('Invalid IPv4 header or length')
    if int.from_bytes(raw[6:8], 'big') & 0x3fff:
        raise ValueError('Fragments are outside the lab format')
    transport = {1: 'ICMP', 6: 'TCP', 17: 'UDP'}.get(raw[9])
    if not transport:
        raise ValueError('Unsupported IP protocol')
    segment = raw[20:]
    if len(segment) < (20 if transport == 'TCP' else 8):
        raise ValueError('Truncated transport header')
    src = dst = None
    size = 8
    label = transport
    if transport != 'ICMP':
        src, dst = unpack_from('!HH', segment)
        if transport == 'UDP' and unpack_from('!H', segment, 4)[0] != len(segment):
            raise ValueError('Invalid UDP length')
        if transport == 'TCP':
            size = (segment[12] >> 4) * 4
            if not 20 <= size <= len(segment):
                raise ValueError('Invalid TCP header size')
    elif segment[0] not in (0, 8) or segment[1]:
        raise ValueError('Expected ICMP echo')
    body = segment[size:]
    text = ''.join(chr(c) if 32 <= c < 127 else '.' for c in body)
    if transport == 'UDP' and dst == 53:
        if len(body) != 29 or body[2:12] != bytes.fromhex('01000001000000000000') or body[12:] != b'\x03lab\x07example\x00\x00\x01\x00\x01':
            raise ValueError('Expected the lab DNS query')
        label, text = 'DNS', 'A query for lab.example'
    elif transport == 'TCP' and 80 in (src, dst) and body.startswith((b'GET ', b'HTTP/1.1 ')):
        label, text = 'HTTP', text.split('..')[0]
    elif transport == 'ICMP':
        text = ('Echo request: ' if segment[0] else 'Echo reply: ') + text
    return dict(utc=stamp.astimezone(timezone.utc).isoformat(), source=str(IPv4Address(raw[12:16])),
                destination=str(IPv4Address(raw[16:20])), sport=src, dport=dst, transport=transport,
                protocol=label, length=len(raw), ip_header=20, next_header=size,
                payload=len(body), preview=text[:preview])
