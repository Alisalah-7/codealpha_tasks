"""Single-writer EVE follower. Persist offsets and incidents atomically."""
import datetime as dt
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import sqlite3
import time


def clean(value):
    if not isinstance(value, str):
        raise ValueError
    return ''.join(c for c in value[:90] if c.isprintable())


def endpoint(value):
    ip = ipaddress.ip_address(clean(value))
    return str(ipaddress.ip_network((ip, 24 if ip.version == 4 else 64), strict=False))


def parse(line):
    e = json.loads(line)
    kind = clean(e['event_type'])
    if kind != 'alert':
        return
    a = e['alert']
    sid, level = a['signature_id'], a['severity']
    if type(sid) != int or sid <= 0 or type(level) != int or level not in range(1, 256):
        raise ValueError
    stamp = clean(e['timestamp'])
    dt.datetime.fromisoformat(stamp)
    item = dict(time=stamp, rule=sid, severity=level, category=clean(a.get('category','Unknown')),
                protocol=clean(e['proto']), source=endpoint(e['src_ip']), destination=endpoint(e['dest_ip']),
                action=clean(a.get('action','Unknown')), disposition=clean(e.get('verdict',{}).get('action','Unknown')))
    if level <= 2:
        item['ticket'] = dict(status='Open', created=dt.datetime.now(dt.timezone.utc).isoformat(),
                              reason='Priority 1 or 2', followup='Check rule context and approved lab activity before escalation.')
    key = hashlib.sha256(json.dumps(e,sort_keys=True).encode()).hexdigest()
    return key, item


class Reader:
    def __init__(self, folder, label):
        self.root = Path(folder)
        self.label = label
        (self.root/'web').mkdir(parents=True,exist_ok=True)
        self.db = sqlite3.connect(self.root/'state.db')
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS alerts(id TEXT PRIMARY KEY, data TEXT);
        CREATE TABLE IF NOT EXISTS cursor(pos INTEGER, identity TEXT, tail BLOB, errors INTEGER);
        INSERT INTO cursor SELECT 0,'',X'',0 WHERE NOT EXISTS (SELECT 1 FROM cursor);
        """)

    def poll(self, path):
        with self.db:
            pos, identity, tail, errors = self.db.execute('SELECT * FROM cursor').fetchone()
            status = 'Waiting for input'
            try:
                stream = open(path,'rb')
            except FileNotFoundError:
                stream = None
            if stream:
                with stream:
                    stat = os.fstat(stream.fileno())
                    current = str((stat.st_dev,stat.st_ino))
                    stream.seek(pos-len(tail))
                    if current != identity or stat.st_size < pos or stream.read(len(tail)) != tail:
                        pos = 0
                    stream.seek(pos)
                    status = 'Reading EVE'
                    for _ in range(5000):
                        line = stream.readline()
                        if not line.endswith(b'\n'):
                            if line:
                                status = 'Waiting for newline'
                            break
                        pos = stream.tell()
                        try:
                            result = parse(line)
                            if result:
                                key, item = result
                                self.db.execute('INSERT OR IGNORE INTO alerts VALUES (?,?)',(key,json.dumps(item)))
                        except (ValueError,KeyError,TypeError,AttributeError,RecursionError):
                            errors += 1
                    stream.seek(max(0,pos-128))
                    tail = stream.read(min(pos,128))
                    self.db.execute('UPDATE cursor SET pos=?, identity=?, tail=?, errors=?',(pos,current,tail,errors))
        rows = [json.loads(data) for data, in self.db.execute('SELECT data FROM alerts ORDER BY rowid DESC')]
        view = dict(label=self.label,status=status,invalid=errors,events=rows)
        temp = self.root/'view.tmp'
        temp.write_text(json.dumps(view),encoding='utf8')
        temp.replace(self.root/'web/events.json')
        return view

    def follow(self,path,stop,interval=1):
        try:
            while not stop.is_set():
                self.poll(path)
                stop.wait(interval)
        finally:
            self.db.close()
