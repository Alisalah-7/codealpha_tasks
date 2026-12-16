"""Run only in a disposable, preconfigured loopback-only Linux namespace."""
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import tempfile
import time
from reader import Reader

HERE = Path(__file__).resolve().parent
CLIENT = '192.0.2.10'
DNS = '198.51.100.53'
WEB = '198.51.100.80'


def isolated():
    if os.readlink('/proc/self/ns/net') == os.readlink('/proc/1/ns/net'):
        raise RuntimeError('A separate network namespace is required')
    if [name for _, name in socket.if_nameindex()] != ['lo']:
        raise RuntimeError('Only loopback is permitted')
    for version in ('-4', '-6'):
        if subprocess.check_output(['ip', version, 'route', 'show', 'default']).strip():
            raise RuntimeError('Unexpected default route')
    for addr in (DNS, WEB, CLIENT):
        route = json.loads(subprocess.check_output(['ip', '-j', 'route', 'get', addr]))[0]
        if route.get('dev') != 'lo' or route.get('type') != 'local':
            raise RuntimeError('Non-local destination')
    print('Isolation verified: separate namespace, only lo, no default route, local destinations')


def dns(label):
    with socket.socket(type=socket.SOCK_DGRAM) as server, socket.socket(type=socket.SOCK_DGRAM) as client:
        server.bind((DNS, 53))
        server.settimeout(2)
        client.bind((CLIENT, 0))
        packet = bytes.fromhex('000101000001000000000000') + bytes([len(label)]) + label
        packet += b'\x07example\x00\x00\x01\x00\x01'
        client.sendto(packet, (DNS, 53))
        if server.recv(512) != packet:
            raise RuntimeError('DNS delivery failed')


def http(port, path):
    with socket.socket() as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((WEB, port))
        server.listen(1)
        server.settimeout(2)
        with socket.create_connection((WEB, port), timeout=2, source_address=(CLIENT, 0)) as client:
            with server.accept()[0] as peer:
                peer.settimeout(2)
                client.sendall(f'GET {path} HTTP/1.1\r\nHost: lab.example\r\n\r\n'.encode())
                peer.recv(1024)
                peer.sendall(b'HTTP/1.1 204 No Content\r\nConnection: close\r\n\r\n')
                client.recv(1024)


def run(folder):
    isolated()
    cmd = ['suricata', '-c', str(HERE/'lab.yaml'), '-S', str(HERE/'lab.rules'),
           '-l', str(folder), '--pcap=lo', '-k', 'none', '--runmode', 'single']
    reader = Reader(folder, 'Synthetic traffic / isolated live capture')
    eve = folder/'eve.json'
    proc = subprocess.Popen(cmd, cwd=folder)
    expected = []
    try:
        for _ in range(100):
            if proc.poll() is not None:
                raise RuntimeError('Capture exited early')
            if eve.exists():
                break
            time.sleep(.1)
        time.sleep(3)
        for label, send, sid in [
            ('quiet', lambda: None, None),
            ('ordinary DNS', lambda: dns(b'news'), None),
            ('ordinary HTTP', lambda: http(80, '/news'), None),
            ('DNS indicator', lambda: dns(b'signal'), 1000001),
            ('marked HTTP', lambda: http(80, '/lab-marker'), 1000002),
            ('policy GET', lambda: http(8080, '/news'), 1000003),
            ('quiet after', lambda: None, None)
        ]:
            if proc.poll() is not None:
                raise RuntimeError('Capture stopped')
            send()
            if sid:
                expected.append(sid)
            for _ in range(10):
                time.sleep(.2)
                snapshot = reader.poll(eve)
            observed = [e['rule'] for e in reversed(snapshot['events'])]
            print(label, 'cumulative', observed)
            if observed != expected:
                raise RuntimeError('Unexpected live alert sequence')
    finally:
        if proc.poll() is None:
            proc.send_signal(signal.SIGINT)
            proc.wait(timeout=15)
    final = reader.poll(eve)
    reader.db.close()
    raw = [json.loads(line) for line in eve.read_text().splitlines()]
    ids = [e['alert']['signature_id'] for e in raw if e['event_type'] == 'alert']
    tickets = sum('ticket' in e for e in final['events'])
    print('Live EVE IDs', ids, 'tickets', tickets, 'invalid', final['invalid'])
    if proc.returncode or ids != expected or tickets != 2 or final['invalid']:
        raise RuntimeError('Live reconciliation failed')
    print('PASS isolated live capture')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as directory:
        run(Path(directory))
