import json
from pathlib import Path
import tempfile
import threading
import time
import unittest
from task_04_network_ids.reader import Reader
from task_04_network_ids.fixtures import generate


class Pipeline(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.path=self.root/'eve.json'
        self.lines=generate(self.root).read_bytes().splitlines(keepends=True)
        self.reader=Reader(self.root,'Synthetic')
        self.addCleanup(self.reader.db.close)

    def poll(self):
        return self.reader.poll(self.path)

    def test_missing(self):
        self.assertEqual(self.poll()['status'],'Waiting for input')

    def test_invalid(self):
        self.path.write_bytes(b'{\n{}\nnull\n'+self.lines[0].replace(b'1000001',b'null')+self.lines[0])
        self.assertEqual(self.poll()['invalid'],4)
        self.assertEqual(len(self.poll()['events']),1)

    def test_no_alert(self):
        self.path.write_bytes(b'{"event_type":"flow"}\n')
        self.assertFalse(self.poll()['events'])

    def test_partial(self):
        self.path.write_bytes(self.lines[0][:-1])
        self.assertFalse(self.poll()['events'])
        with self.path.open('ab') as f:
            f.write(b'\n')
        self.assertEqual(len(self.poll()['events']),1)

    def test_restart(self):
        self.path.write_bytes(self.lines[0])
        self.poll()
        self.reader.db.close()
        other=Reader(self.root,'Synthetic')
        self.addCleanup(other.db.close)
        with self.path.open('ab') as f:
            f.writelines(self.lines)
        self.assertEqual(len(other.poll(self.path)['events']),3)

    def test_rotation(self):
        self.path.write_bytes(self.lines[1])
        self.poll()
        self.path.rename(self.root/'old')
        self.path.write_bytes(self.lines[2])
        self.assertEqual(len(self.poll()['events']),2)
        self.path.write_bytes(self.lines[0])
        self.assertEqual(len(self.poll()['events']),3)

    def test_identity(self):
        first=self.lines[0]
        self.path.write_bytes(first+first+first.replace(b'192.0.2.10',b'192.0.2.11'))
        self.assertEqual(len(self.poll()['events']),2)

    def test_tickets(self):
        self.path.write_bytes(b''.join(self.lines))
        result=self.poll()
        self.assertEqual([e['rule'] for e in result['events'] if 'ticket' in e],[1000003,1000002])
        self.assertNotIn('192.0.2.10',str(result))
        self.assertEqual(json.loads((self.root/'web/events.json').read_text()),result)

    def test_deterministic(self):
        generate(self.root/'second')
        files=list(self.root.glob('*.pcap'))
        self.assertEqual(len(files),5)
        for f in files:
            self.assertEqual(f.read_bytes(),(self.root/'second'/f.name).read_bytes())

    def test_continuous(self):
        stop=threading.Event()
        folder=self.root/'watch'
        def watch():
            Reader(folder,'Synthetic').follow(self.path,stop,.04)
        worker=threading.Thread(target=watch)
        worker.start()
        try:
            for count in range(4):
                if count:
                    with self.path.open('ab') as f:
                        f.write(self.lines[count-1])
                for _ in range(100):
                    snapshot=folder/'web/events.json'
                    if snapshot.exists() and len(json.loads(snapshot.read_text())['events'])==count:
                        break
                    time.sleep(.02)
                else:
                    self.fail('Follower timeout')
        finally:
            stop.set()
            worker.join(3)
        self.assertFalse(worker.is_alive())
