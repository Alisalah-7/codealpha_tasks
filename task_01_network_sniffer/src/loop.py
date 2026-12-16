import socket

HOST = '127.0.0.1'
MESSAGE = b'LAB: hello loopback'


def exchange():
    with socket.socket(type=socket.SOCK_DGRAM) as tx, socket.socket(type=socket.SOCK_DGRAM) as rx:
        for sock in (tx, rx):
            sock.bind((HOST, 0))
            sock.settimeout(2)
        tx.connect(rx.getsockname())
        rx.connect(tx.getsockname())
        message = MESSAGE
        tx.send(message)
        if rx.recv(256) != message:
            raise ValueError('Unexpected demo message')
        return dict(host=HOST, sender=tx.getsockname()[1], receiver=rx.getsockname()[1],
                    message=message.decode(), bytes=len(message))
