"""Deterministic Ethernet fixtures. No sockets or network access."""
from ipaddress import IPv4Address
import struct
import json

cases = {
    'dns': (53, 'signal', [1000001]),
    'ordinary-dns': (53, 'news', []),
    'http': (80, '/lab-marker', [1000002]),
    'ordinary-http': (80, '/news', []),
    'policy': (8080, '/news', [1000003])
}


def checksum(data):
    data += bytes(len(data)%2)
    total = sum(n for n, in struct.iter_unpack('!H',data))
    while total >> 16:
        total = (total & 65535) + (total >> 16)
    return total ^ 65535


def packets(port, marker):
    client = IPv4Address('192.0.2.10').packed
    server = IPv4Address('198.51.100.53' if port == 53 else '198.51.100.80').packed

    def frame(proto, segment, reverse=False):
        addresses = server+client if reverse else client+server
        pseudo = addresses + struct.pack('!BBH',0,proto,len(segment))
        idx = 6 if proto == 17 else 16
        segment = segment[:idx]+struct.pack('!H',checksum(pseudo+segment))+segment[idx+2:]
        ip = struct.pack('!BBHHHBBH',69,0,len(segment)+20,1,0,64,proto,0)+addresses
        return bytes.fromhex('0200000000020200000000010800')+ip[:10]+struct.pack('!H',checksum(ip))+addresses+segment

    if port == 53:
        query = struct.pack('!6H',1,256,1,0,0,0)+bytes([len(marker)])+marker.encode()+b'\x07example\x00\x00\x01\x00\x01'
        yield frame(17,struct.pack('!4H',49000,53,8+len(query),0)+query)
    else:
        def tcp(seq,ack,flags,reverse=False,data=b''):
            ports = (port,49000) if reverse else (49000,port)
            return frame(6,struct.pack('!HHIIBBHHH',*ports,seq,ack,80,flags,8192,0,0)+data,reverse)
        request = f'GET {marker} HTTP/1.1\r\nHost: lab.example\r\n\r\n'.encode()
        yield tcp(1,0,2)
        yield tcp(10,2,18,True)
        yield tcp(2,11,16)
        yield tcp(2,11,24,data=request)
        yield tcp(11,2+len(request),16,True)


def generate(folder):
    folder.mkdir(parents=True,exist_ok=True)
    samples = []
    for i,(name,(port,marker,expected)) in enumerate(cases.items()):
        with (folder/(name+'.pcap')).open('wb') as output:
            output.write(struct.pack('<IHHIIII',0xa1b2c3d4,2,4,0,0,65535,1))
            for j,data in enumerate(packets(port,marker)):
                output.write(struct.pack('<IIII',1700000000+i,j*1000,len(data),len(data))+data)
        if expected:
            samples.append(dict(timestamp=f'2026-01-01T12:00:0{i}+00:00',event_type='alert',
                src_ip='192.0.2.10',dest_ip='198.51.100.53' if port==53 else '198.51.100.80',
                proto='UDP' if port==53 else 'TCP',alert=dict(signature_id=expected[0],
                category='Synthetic '+name,severity=3 if port==53 else 2,action='allowed')))
    path = folder/'sample.ndjson'
    path.write_text(''.join(json.dumps(e)+'\n' for e in samples))
    return path
