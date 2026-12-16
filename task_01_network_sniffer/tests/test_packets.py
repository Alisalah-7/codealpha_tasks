import csv
import io
import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError
from app import analyze, server
from fixtures.generate import samples
from src.parse import parse
from src.loop import exchange
from src.stats import select, summarize
from src.storage import config, export


class Analysis(unittest.TestCase):
    def setUp(self):
        self.rows = analyze(80)
        self.sample = next(samples())

    def test_protocols(self):
        self.assertEqual([r['protocol'] for r in self.rows], 'DNS TCP TCP UDP ICMP HTTP HTTP UDP ICMP TCP'.split())
        self.assertEqual([r['transport'] for r in self.rows], 'UDP TCP TCP UDP ICMP TCP TCP UDP ICMP TCP'.split())

    def test_addresses(self):
        r = self.rows[6]
        self.assertEqual((r['source'],r['sport'],r['destination'],r['dport']),
                         ('198.51.100.20',80,'192.0.2.10',51003))
        self.assertIsNone(self.rows[4]['sport'])

    def test_time(self):
        self.sample['utc'] = '2026-01-01T16:00:00+04:00'
        self.assertEqual(parse(self.sample)['utc'], '2026-01-01T12:00:00+00:00')
        self.sample['utc'] = '2026-01-01'
        self.assertRaises(ValueError, parse, self.sample)

    def test_lengths(self):
        self.assertEqual([r['length'] for r in self.rows], [57,45,45,35,32,83,80,31,32,44])
        for r in self.rows:
            self.assertEqual(r['length'], r['payload']+r['next_header']+20)

    def test_previews(self):
        self.assertEqual(self.rows[5]['preview'], 'GET /status HTTP/1.1')
        self.assertEqual(parse(self.sample, 7)['preview'], 'A query')
        self.assertIn('reply', self.rows[8]['preview'])

    def test_malformed(self):
        for bad in [None, {}, 42, dict(self.sample, hex='0z'),dict(self.sample, hex=self.sample['hex'][:-2])]:
            self.assertRaises(ValueError, parse, bad)
        for i in (0, 6, 25, 32):
            raw = bytearray.fromhex(self.sample['hex'])
            raw[i] ^= 1
            self.assertRaises(ValueError, parse, dict(self.sample, hex=raw.hex()))

    def test_unsupported(self):
        raw = bytearray.fromhex(self.sample['hex'])
        raw[9] = 250
        with self.assertRaisesRegex(ValueError,'Unsupported'):
            parse(dict(self.sample, hex=raw.hex()))

    def test_empty(self):
        self.assertEqual(summarize([]), dict(count=0, bytes=0, mean=0, distribution={}))
        self.assertEqual(json.loads(export([], 'json')), [])

    def test_stats(self):
        self.assertEqual(summarize(self.rows), dict(count=10, bytes=484, mean=48.4,
                         distribution=dict(TCP=3, UDP=2, ICMP=2, DNS=1, HTTP=2)))

    def test_filter(self):
        self.assertEqual(select(self.rows,'HTTP'),self.rows[5:7])
        self.assertEqual(summarize(select(self.rows,'UDP'))['bytes'],66)
        self.assertRaises(ValueError,select,self.rows,'IP')

    def test_export(self):
        self.assertEqual(json.loads(export(self.rows,'json')),self.rows)
        data = list(csv.DictReader(io.StringIO(export(self.rows,'csv'))))
        self.assertEqual(len(data),10)
        self.assertEqual(sum(int(r['length']) for r in data),484)
        self.assertEqual(data[4]['sport'],'')
        self.assertRaises(ValueError,export,self.rows,'html')

    def test_config(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)/'config.json'
            for value in [None,{},dict(port=8000,preview=80),dict(port=False,preview=80),dict(port=0,preview=0)]:
                p.write_text(json.dumps(value))
                self.assertRaises(ValueError,config,p)
            p.write_text('{"port":0,"preview":10}')
            self.assertEqual(config(p)['preview'],10)

    def test_loopback(self):
        result = exchange()
        self.assertEqual(result['host'],'127.0.0.1')
        self.assertNotEqual(result['sender'],result['receiver'])
        self.assertEqual(result['message'],'LAB: hello loopback')
        self.assertEqual(result['bytes'],19)

    def test_server_shutdown(self):
        with server(dict(port=0,preview=80)) as http:
            thread = threading.Thread(target=http.serve_forever)
            thread.start()
            try:
                url = 'http://127.0.0.1:'+str(http.server_port)
                with urlopen(url+'/records?label=TCP',timeout=3) as res:
                    self.assertEqual(json.load(res)['stats']['bytes'],134)
                for path,code in [('/records?label=bad',400),('/../app.py',404)]:
                    with self.assertRaises(HTTPError) as err:
                        urlopen(url+path,timeout=3)
                    self.assertEqual(err.exception.code,code)
                    err.exception.close()
            finally:
                http.shutdown()
                thread.join(3)
            self.assertFalse(thread.is_alive())
        self.assertEqual(http.fileno(),-1)
